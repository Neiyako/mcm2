"""Leakage-safe validation: time CV, block bootstrap, conformal, ablations."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Callable, Sequence

import numpy as np
import pandas as pd

from .models import regression_metrics


def blocked_time_folds(n: int, n_folds: int = 5, min_train: int | None = None) -> list[tuple[np.ndarray, np.ndarray]]:
    """Expanding-window time-series folds (train always precedes validation)."""
    if n_folds < 2:
        raise ValueError("n_folds must be >= 2")
    if min_train is None:
        min_train = max(10, int(n * 0.4))
    remaining = n - min_train
    if remaining < n_folds:
        folds = []
        step = max(1, remaining)
        for k in range(1, n_folds + 1):
            cut = min_train + int(round(remaining * k / n_folds))
            fold_end = min(n, cut + max(1, remaining // n_folds))
            folds.append((np.arange(0, cut), np.arange(cut, fold_end)))
        return [(tr, va) for tr, va in folds if len(tr) and len(va)]
    step = remaining // n_folds
    folds = []
    for k in range(n_folds):
        cut = min_train + k * step
        end = n if k == n_folds - 1 else cut + step
        folds.append((np.arange(0, cut), np.arange(cut, end)))
    return folds


def blocked_cv(
    model_factory: Callable[[], Any],
    X: np.ndarray,
    y: np.ndarray,
    *,
    n_folds: int = 5,
    metric: Callable[[np.ndarray, np.ndarray], float] | None = None,
) -> dict[str, Any]:
    """Expanding-window CV for a scikit-learn-like estimator factory."""
    if metric is None:
        metric = lambda yt, yp: float(np.sqrt(np.mean((yt - yp) ** 2)))
    scores = []
    for tr, va in blocked_time_folds(len(y), n_folds=n_folds):
        model = model_factory()
        model.fit(X[tr], y[tr])
        pred = model.predict(X[va])
        scores.append(float(metric(y[va], pred)))
    return {
        "fold_scores": scores,
        "mean": float(np.mean(scores)),
        "std": float(np.std(scores, ddof=1)) if len(scores) > 1 else 0.0,
        "n_folds": len(scores),
    }


def split_conformal_quantile(residuals: np.ndarray, alpha: float = 0.1) -> float:
    """Finite-sample split-conformal quantile of absolute residuals."""
    r = np.abs(np.asarray(residuals, dtype=float))
    n = len(r)
    if n == 0:
        raise ValueError("empty calibration residuals")
    level = min(1.0, np.ceil((n + 1) * (1.0 - alpha)) / n)
    return float(np.quantile(r, level, method="higher"))


def split_conformal_intervals(
    y_cal: np.ndarray,
    pred_cal: np.ndarray,
    pred_test: np.ndarray,
    alpha: float = 0.1,
) -> dict[str, Any]:
    """Split conformal intervals using absolute calibration residuals."""
    q = split_conformal_quantile(np.asarray(y_cal) - np.asarray(pred_cal), alpha)
    p = np.asarray(pred_test, dtype=float)
    return {
        "q": q, "alpha": alpha,
        "lower": p - q, "upper": p + q,
    }


def conformal_report(
    y_true: np.ndarray,
    lower: np.ndarray,
    upper: np.ndarray,
    *,
    alpha: float = 0.1,
) -> dict[str, float]:
    """Coverage and width diagnostics for intervals."""
    yt = np.asarray(y_true, dtype=float)
    lo = np.asarray(lower, dtype=float)
    hi = np.asarray(upper, dtype=float)
    covered = (yt >= lo) & (yt <= hi)
    return {
        "n": int(len(yt)),
        "nominal_coverage": float(1 - alpha),
        "empirical_coverage": float(np.mean(covered)),
        "coverage_gap": float(np.mean(covered) - (1 - alpha)),
        "mean_width": float(np.mean(hi - lo)),
        "median_width": float(np.median(hi - lo)),
    }


def group_conformal_quantiles(
    residuals: np.ndarray,
    groups: np.ndarray,
    alpha: float = 0.1,
    *,
    min_group_size: int = 30,
) -> dict[Any, float]:
    """Mondrian/group-conditional conformal quantiles with fallback to global."""
    r = np.abs(np.asarray(residuals, dtype=float))
    g = np.asarray(groups)
    global_q = split_conformal_quantile(r, alpha)
    out: dict[Any, float] = {}
    for group in pd.unique(g):
        mask = g == group
        out[group] = split_conformal_quantile(r[mask], alpha) if mask.sum() >= min_group_size else global_q
    return out


def interval_bounds_by_group(
    pred: np.ndarray, groups: np.ndarray, quantiles: dict[Any, float]
) -> tuple[np.ndarray, np.ndarray]:
    q = np.asarray([quantiles.get(g, np.nan) for g in groups], dtype=float)
    return pred - q, pred + q


def residual_stratification(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    stratum: np.ndarray | pd.Series,
    *,
    bins: Sequence[float] | None = None,
    labels: Sequence[str] | None = None,
) -> pd.DataFrame:
    """MAE/RMSE/bias per stratum (optionally binning a continuous variable)."""
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    s = pd.Series(stratum)
    if bins is not None:
        s = pd.cut(pd.to_numeric(s, errors="coerce"), bins=list(bins), labels=labels, right=False)
    df = pd.DataFrame({"y": yt, "pred": yp, "stratum": s.values}).dropna(subset=["stratum"])
    rows = []
    for name, g in df.groupby("stratum", observed=True):
        err = g["pred"].to_numpy() - g["y"].to_numpy()
        rows.append({
            "stratum": str(name), "n": int(len(g)),
            "mae": float(np.mean(np.abs(err))),
            "rmse": float(np.sqrt(np.mean(err ** 2))),
            "bias": float(np.mean(err)),
            "mean_true": float(g["y"].mean()),
        })
    return pd.DataFrame(rows)


def ablation_study(
    model_factory: Callable[[], Any],
    X: pd.DataFrame,
    y: np.ndarray,
    feature_groups: dict[str, Sequence[str]],
    *,
    evaluate: Callable[[np.ndarray, np.ndarray], dict[str, float]] | None = None,
) -> pd.DataFrame:
    """Drop-one-group ablation on a fixed train/test split supplied by caller.

    ``feature_groups`` maps group name -> columns. The caller should pass
    ``X`` restricted to training rows if needed; this helper only reports the
    delta in the primary metric for dropped groups relative to full features.
    """
    if evaluate is None:
        evaluate = lambda yt, yp: regression_metrics(yt, yp)
    # Caller is expected to fit/score externally; here we return a fold-level
    # helper using the last 25% of rows as validation for standalone use.
    cut = int(len(X) * 0.75)
    Xtr, Xva = X.iloc[:cut], X.iloc[cut:]
    ytr, yva = y[:cut], y[cut:]
    base = model_factory(); base.fit(Xtr, ytr)
    base_metrics = evaluate(yva, base.predict(Xva))
    rows = []
    for name, cols in feature_groups.items():
        cols = [c for c in cols if c in X.columns]
        keep = [c for c in X.columns if c not in cols]
        if not keep:
            continue
        m = model_factory(); m.fit(Xtr[keep], ytr)
        metrics = evaluate(yva, m.predict(Xva[keep]))
        rows.append({
            "dropped_group": name, "n_dropped": len(cols),
            "baseline_rmse": base_metrics.get("rmse"),
            "ablated_rmse": metrics.get("rmse"),
            "rmse_delta": (metrics.get("rmse") or 0) - (base_metrics.get("rmse") or 0),
            "baseline_r2": base_metrics.get("r2"), "ablated_r2": metrics.get("r2"),
            "r2_delta": (metrics.get("r2") or 0) - (base_metrics.get("r2") or 0),
        })
    return pd.DataFrame(rows).sort_values("rmse_delta", ascending=False).reset_index(drop=True)


def one_at_a_time_sensitivity(
    model_factory: Callable[[], Any],
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    X_eval: pd.DataFrame,
    y_eval: np.ndarray,
    perturbations: dict[str, list[float]],
    *,
    feature: str,
    evaluate: Callable[[np.ndarray, np.ndarray], dict[str, float]] | None = None,
) -> pd.DataFrame:
    """OAT sensitivity: scale one feature column by factors and re-evaluate."""
    if evaluate is None:
        evaluate = lambda yt, yp: regression_metrics(yt, yp)
    base = model_factory(); base.fit(X_train, y_train)
    base_m = evaluate(y_eval, base.predict(X_eval))
    rows = []
    for factor in perturbations.get("factors", [0.8, 0.9, 1.0, 1.1, 1.2]):
        Xt = X_train.copy(); Xe = X_eval.copy()
        Xt[feature] = Xt[feature] * factor
        Xe[feature] = Xe[feature] * factor
        m = model_factory(); m.fit(Xt, y_train)
        met = evaluate(y_eval, m.predict(Xe))
        rows.append({
            "feature": feature, "factor": factor,
            "rmse": met.get("rmse"), "r2": met.get("r2"),
            "rmse_delta_vs_base": (met.get("rmse") or 0) - (base_m.get("rmse") or 0),
        })
    return pd.DataFrame(rows)


@dataclass
class ValidationVerdict:
    check: str
    criterion: str
    observed: float
    threshold: float
    verdict: str
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def three_state_verdict(check: str, observed: float, threshold: float, *, higher_is_better: bool = True,
                        detail: str = "") -> ValidationVerdict:
    """Two-threshold three-state verdict: PASS / CONDITIONAL_PASS / FAIL."""
    if higher_is_better:
        if observed >= threshold:
            state = "PASS"
        elif observed >= 0.9 * threshold:
            state = "CONDITIONAL_PASS"
        else:
            state = "FAIL"
    else:
        if observed <= threshold:
            state = "PASS"
        elif observed <= threshold * 1.1:
            state = "CONDITIONAL_PASS"
        else:
            state = "FAIL"
    return ValidationVerdict(check, f"{'≥' if higher_is_better else '≤'} {threshold}", float(observed),
                             float(threshold), state, detail)
