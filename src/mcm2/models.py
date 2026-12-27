"""Model zoo, metrics and competition-style model selection.

The module deliberately keeps a small, explicit model registry:

- level 0: mean / linear baseline
- level 1: ridge / lasso / elastic net
- level 2: random forest / gradient boosting (LightGBM / XGBoost)
- level 3: MLP (scikit-learn) and optional PyTorch MLP
- level 4: custom / hybrid models supplied by the caller

Every model returns a :class:`ModelResult` with fit time, parameters, and
out-of-sample metrics. No model is assumed better because it is more complex.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field, asdict
from typing import Any, Callable, Protocol

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor


def regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    """Standard regression metrics, including bias, Pearson r and negative rate."""
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    if yt.size == 0:
        return {}
    rmse = float(np.sqrt(mean_squared_error(yt, yp)))
    out = {
        "n": int(yt.size),
        "r2": float(r2_score(yt, yp)),
        "rmse": rmse,
        "mae": float(mean_absolute_error(yt, yp)),
        "bias": float(np.mean(yp - yt)),
        "mean_true": float(np.mean(yt)),
        "mean_pred": float(np.mean(yp)),
        "pearson_r": float(np.corrcoef(yt, yp)[0, 1]) if yt.size > 1 else float("nan"),
        "negative_rate": float(np.mean(yp < 0)),
    }
    denom = float(np.mean(yt))
    out["nrmse_mean"] = float(rmse / abs(denom)) if abs(denom) > 1e-30 else float("nan")
    return out


def relative_total_error(y_true_total: float, y_pred_total: float) -> dict[str, float]:
    """Error of an aggregate total (not per-cell): relative bias and magnitude."""
    diff = y_pred_total - y_true_total
    return {
        "true_total": float(y_true_total),
        "pred_total": float(y_pred_total),
        "abs_error": float(diff),
        "relative_bias": float(diff / y_true_total) if y_true_total else float("nan"),
        "relative_rmse_magnitude": float(abs(diff) / abs(y_true_total)) if y_true_total else float("nan"),
    }


def efficiency(r2: float, ceiling: float) -> float:
    """Fraction of the attainable ceiling achieved (R2 / R2_ceiling)."""
    if ceiling == 0 or not np.isfinite(ceiling):
        return float("nan")
    return float(r2 / ceiling)


@dataclass
class ModelResult:
    name: str
    estimator: Any
    train_metrics: dict[str, float]
    val_metrics: dict[str, float] = field(default_factory=dict)
    test_metrics: dict[str, float] = field(default_factory=dict)
    fit_seconds: float = 0.0
    predict_seconds: float = 0.0
    params: dict[str, Any] = field(default_factory=dict)
    complexity_level: int = 0
    interpretability: float = 1.0
    notes: str = ""

    def to_dict(self, include_estimator: bool = False) -> dict[str, Any]:
        d = {
            "name": self.name, "train_metrics": self.train_metrics,
            "val_metrics": self.val_metrics, "test_metrics": self.test_metrics,
            "fit_seconds": self.fit_seconds, "predict_seconds": self.predict_seconds,
            "params": self.params, "complexity_level": self.complexity_level,
            "interpretability": self.interpretability, "notes": self.notes,
        }
        if include_estimator:
            d["estimator"] = type(self.estimator).__name__
        return d


def _fit_predict(
    name: str,
    estimator: BaseEstimator,
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray | None = None,
    y_val: np.ndarray | None = None,
    X_test: np.ndarray | None = None,
    y_test: np.ndarray | None = None,
    *,
    complexity_level: int = 0,
    interpretability: float = 1.0,
    params: dict[str, Any] | None = None,
    notes: str = "",
) -> ModelResult:
    t0 = time.perf_counter()
    estimator.fit(X_train, y_train)
    fit_s = time.perf_counter() - t0
    pred_train = estimator.predict(X_train)
    res = ModelResult(
        name=name, estimator=estimator,
        train_metrics=regression_metrics(y_train, pred_train),
        fit_seconds=round(fit_s, 4), params=dict(params or {}),
        complexity_level=complexity_level, interpretability=interpretability, notes=notes,
    )
    if X_val is not None and y_val is not None:
        res.val_metrics = regression_metrics(y_val, estimator.predict(X_val))
    if X_test is not None and y_test is not None:
        t0 = time.perf_counter()
        pred = estimator.predict(X_test)
        res.predict_seconds = round(time.perf_counter() - t0, 4)
        res.test_metrics = regression_metrics(y_test, pred)
    return res


def fit_baseline_mean(X_train, y_train, X_val=None, y_val=None, X_test=None, y_test=None) -> ModelResult:
    """Baseline: predict the training mean."""
    class _Mean(BaseEstimator):
        def fit(self, X, y):
            self.mean_ = float(np.mean(y)); return self
        def predict(self, X):
            return np.full(len(X), self.mean_)
    return _fit_predict("mean_baseline", _Mean(), X_train, y_train, X_val, y_val, X_test, y_test,
                        complexity_level=0, interpretability=1.0)


def linear_pipeline(kind: str = "ols", **kwargs: Any) -> Pipeline:
    """Build a standardized linear model pipeline."""
    if kind == "ols":
        est = LinearRegression()
    elif kind == "ridge":
        est = Ridge(alpha=float(kwargs.get("alpha", 1.0)))
    elif kind == "lasso":
        est = Lasso(alpha=float(kwargs.get("alpha", 1e-4)), max_iter=5000, random_state=42)
    elif kind == "elasticnet":
        est = ElasticNet(alpha=float(kwargs.get("alpha", 1e-4)), l1_ratio=float(kwargs.get("l1_ratio", 0.5)),
                         max_iter=5000, random_state=42)
    else:
        raise ValueError(f"unknown linear kind: {kind}")
    return Pipeline([("scale", StandardScaler()), ("model", est)])


def fit_linear(kind: str, X_train, y_train, X_val=None, y_val=None, X_test=None, y_test=None, **kwargs) -> ModelResult:
    """Fit OLS/Ridge/Lasso/ElasticNet and evaluate."""
    pipe = linear_pipeline(kind, **kwargs)
    return _fit_predict(
        kind, pipe, X_train, y_train, X_val, y_val, X_test, y_test,
        complexity_level=1 if kind == "ols" else 2,
        interpretability=0.95 if kind in {"ols", "ridge", "lasso", "elasticnet"} else 0.8,
        params={k: v for k, v in kwargs.items() if k != "random_state"},
    )


def fit_random_forest(X_train, y_train, X_val=None, y_val=None, X_test=None, y_test=None, **kwargs) -> ModelResult:
    est = RandomForestRegressor(
        n_estimators=int(kwargs.get("n_estimators", 200)),
        max_depth=kwargs.get("max_depth"),
        min_samples_leaf=int(kwargs.get("min_samples_leaf", 2)),
        random_state=int(kwargs.get("random_state", 42)),
        n_jobs=int(kwargs.get("n_jobs", -1)),
    )
    return _fit_predict("random_forest", est, X_train, y_train, X_val, y_val, X_test, y_test,
                        complexity_level=3, interpretability=0.6, params=kwargs)


def fit_hist_gbdt(X_train, y_train, X_val=None, y_val=None, X_test=None, y_test=None, **kwargs) -> ModelResult:
    est = HistGradientBoostingRegressor(
        max_iter=int(kwargs.get("max_iter", 300)),
        learning_rate=float(kwargs.get("learning_rate", 0.05)),
        max_leaf_nodes=int(kwargs.get("max_leaf_nodes", 31)),
        random_state=int(kwargs.get("random_state", 42)),
    )
    return _fit_predict("hist_gbdt", est, X_train, y_train, X_val, y_val, X_test, y_test,
                        complexity_level=3, interpretability=0.55, params=kwargs)


def fit_lightgbm(X_train, y_train, X_val=None, y_val=None, X_test=None, y_test=None, **kwargs) -> ModelResult:
    try:
        from lightgbm import LGBMRegressor
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("lightgbm not installed") from exc
    est = LGBMRegressor(
        n_estimators=int(kwargs.get("n_estimators", 400)),
        learning_rate=float(kwargs.get("learning_rate", 0.05)),
        num_leaves=int(kwargs.get("num_leaves", 63)),
        random_state=int(kwargs.get("random_state", 42)),
        n_jobs=int(kwargs.get("n_jobs", 4)),
        verbosity=-1,
    )
    return _fit_predict("lightgbm", est, X_train, y_train, X_val, y_val, X_test, y_test,
                        complexity_level=3, interpretability=0.5, params=kwargs)


def fit_xgboost(X_train, y_train, X_val=None, y_val=None, X_test=None, y_test=None, **kwargs) -> ModelResult:
    try:
        from xgboost import XGBRegressor
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("xgboost not installed") from exc
    est = XGBRegressor(
        n_estimators=int(kwargs.get("n_estimators", 400)),
        learning_rate=float(kwargs.get("learning_rate", 0.05)),
        max_depth=int(kwargs.get("max_depth", 6)),
        subsample=float(kwargs.get("subsample", 0.9)),
        colsample_bytree=float(kwargs.get("colsample_bytree", 0.9)),
        random_state=int(kwargs.get("random_state", 42)),
        n_jobs=int(kwargs.get("n_jobs", 4)),
        verbosity=0,
    )
    est.set_params(objective="reg:squarederror")
    return _fit_predict("xgboost", est, X_train, y_train, X_val, y_val, X_test, y_test,
                        complexity_level=3, interpretability=0.45, params=kwargs)


def fit_mlp(X_train, y_train, X_val=None, y_val=None, X_test=None, y_test=None, **kwargs) -> ModelResult:
    est = Pipeline([
        ("scale", StandardScaler()),
        ("model", MLPRegressor(
            hidden_layer_sizes=tuple(kwargs.get("hidden_layer_sizes", (64, 32))),
            activation=kwargs.get("activation", "relu"),
            alpha=float(kwargs.get("alpha", 1e-4)),
            learning_rate_init=float(kwargs.get("learning_rate_init", 1e-3)),
            max_iter=int(kwargs.get("max_iter", 80)),
            batch_size=int(kwargs.get("batch_size", 256)),
            early_stopping=bool(kwargs.get("early_stopping", True)),
            validation_fraction=float(kwargs.get("validation_fraction", 0.1)),
            n_iter_no_change=int(kwargs.get("n_iter_no_change", 8)),
            random_state=int(kwargs.get("random_state", 42)),
        )),
    ])
    return _fit_predict("mlp", est, X_train, y_train, X_val, y_val, X_test, y_test,
                        complexity_level=4, interpretability=0.35, params=kwargs)


MODEL_ZOO: dict[str, Callable[..., ModelResult]] = {
    "mean": fit_baseline_mean,
    "ols": lambda *a, **k: fit_linear("ols", *a, **k),
    "ridge": lambda *a, **k: fit_linear("ridge", *a, **k),
    "lasso": lambda *a, **k: fit_linear("lasso", *a, **k),
    "elasticnet": lambda *a, **k: fit_linear("elasticnet", *a, **k),
    "random_forest": fit_random_forest,
    "hist_gbdt": fit_hist_gbdt,
    "lightgbm": fit_lightgbm,
    "xgboost": fit_xgboost,
    "mlp": fit_mlp,
}


def fit_model(name: str, X_train, y_train, X_val=None, y_val=None, X_test=None, y_test=None, **kwargs) -> ModelResult:
    """Dispatch to a registered model."""
    if name not in MODEL_ZOO:
        raise KeyError(f"unknown model {name!r}; available: {sorted(MODEL_ZOO)}")
    return MODEL_ZOO[name](X_train, y_train, X_val, y_val, X_test, y_test, **kwargs)


def model_comparison_table(results: list[ModelResult], *, primary_metric: str = "rmse") -> pd.DataFrame:
    """Tabulate competition metrics (val/test RMSE, R2, fit time, complexity)."""
    rows = []
    for r in results:
        vm = r.val_metrics or {}
        tm = r.test_metrics or {}
        rows.append({
            "model": r.name,
            "val_rmse": vm.get("rmse"), "val_r2": vm.get("r2"),
            "test_rmse": tm.get("rmse"), "test_r2": tm.get("r2"),
            "test_mae": tm.get("mae"), "test_bias": tm.get("bias"),
            "fit_seconds": r.fit_seconds,
            "complexity_level": r.complexity_level,
            "interpretability": r.interpretability,
        })
    df = pd.DataFrame(rows)
    if not df.empty and primary_metric in df.columns:
        df = df.sort_values(primary_metric, na_position="last").reset_index(drop=True)
    return df


def selection_score(
    result: ModelResult,
    *,
    weights: dict[str, float] | None = None,
    baseline_rmse: float | None = None,
) -> float:
    """Composite model selection score (higher is better).

    Components: relative RMSE gain over baseline (0..1), interpretability
    (0..1), parsimony (1/complexity_level). Unspecified weights are normalized.
    This is an explicit decision aid, not an automatic truth machine.
    """
    w = {"accuracy": 0.55, "interpretability": 0.20, "parsimony": 0.15, "stability": 0.10}
    if weights:
        w.update(weights)
    total = sum(w.values())
    w = {k: v / total for k, v in w.items()}
    rmse = result.val_metrics.get("rmse") or result.train_metrics.get("rmse")
    base = baseline_rmse if baseline_rmse else rmse
    gain = 0.0 if not rmse or not base else max(0.0, min(1.0, 1.0 - rmse / base))
    parsimony = 1.0 / (1.0 + result.complexity_level)
    stability = 1.0  # overwritten by cross-validation score if available
    return float(
        w["accuracy"] * gain + w["interpretability"] * result.interpretability
        + w["parsimony"] * parsimony + w["stability"] * stability
    )
