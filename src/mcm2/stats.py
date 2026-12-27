"""Statistical summaries, diagnostics and resampling helpers."""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Iterable, Sequence

import numpy as np
import pandas as pd
from scipy import stats as sps


def descriptive_table(df: pd.DataFrame, columns: Sequence[str] | None = None) -> pd.DataFrame:
    """Return count/mean/std/min/quantiles/max for numeric columns."""
    cols = list(columns) if columns else [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    rows = []
    for c in cols:
        s = pd.to_numeric(df[c], errors="coerce").dropna()
        if s.empty:
            rows.append({"column": c, "n": 0})
            continue
        q = s.quantile([0.25, 0.5, 0.75]).to_dict()
        rows.append({
            "column": c, "n": int(s.size), "mean": float(s.mean()), "std": float(s.std(ddof=1)),
            "min": float(s.min()), "q25": float(q.get(0.25, np.nan)), "median": float(q.get(0.5, np.nan)),
            "q75": float(q.get(0.75, np.nan)), "max": float(s.max()),
        })
    return pd.DataFrame(rows)


def correlation_matrix(df: pd.DataFrame, columns: Sequence[str], method: str = "pearson") -> pd.DataFrame:
    """Correlation matrix for the requested numeric columns."""
    return df[list(columns)].apply(pd.to_numeric, errors="coerce").corr(method=method)


def correlation_pvalues(df: pd.DataFrame, x: str, y: str, method: str = "pearson") -> dict[str, float]:
    """Pairwise correlation with p-value and 95% Fisher CI (Pearson only)."""
    d = df[[x, y]].apply(pd.to_numeric, errors="coerce").dropna()
    if len(d) < 3:
        return {"n": int(len(d)), "r": float("nan"), "p": float("nan")}
    if method == "pearson":
        r, p = sps.pearsonr(d[x], d[y])
        n = len(d)
        z = np.arctanh(np.clip(r, -0.999999, 0.999999))
        se = 1.0 / np.sqrt(n - 3)
        lo, hi = np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se)
        return {"n": int(n), "r": float(r), "p": float(p), "ci_low": float(lo), "ci_high": float(hi)}
    r, p = sps.spearmanr(d[x], d[y])
    return {"n": int(len(d)), "r": float(r), "p": float(p)}


def hypothesis_tests(df: pd.DataFrame, group_col: str, value_col: str) -> dict[str, Any]:
    """Run Welch t-test (2 groups) and Kruskal-Wallis + one-way ANOVA (k groups)."""
    groups = [g[value_col].dropna().to_numpy(dtype=float) for _, g in df.groupby(group_col)]
    out: dict[str, Any] = {"n_groups": len(groups), "sizes": [len(g) for g in groups]}
    if len(groups) < 2:
        return out
    if len(groups) == 2:
        out["welch_t"] = sps.ttest_ind(groups[0], groups[1], equal_var=False)
        out["mannwhitney"] = sps.mannwhitneyu(groups[0], groups[1], alternative="two-sided")
    if len(groups) >= 3:
        out["anova"] = sps.f_oneway(*groups)
        out["kruskal"] = sps.kruskal(*groups)
    # keep only numeric fields
    clean: dict[str, Any] = {"n_groups": len(groups), "sizes": [len(g) for g in groups]}
    for k, v in out.items():
        if k in {"n_groups", "sizes"}:
            continue
        clean[k] = {"statistic": float(v.statistic), "pvalue": float(v.pvalue)}
    return clean


@dataclass
class BootstrapResult:
    estimate: float
    ci_low: float
    ci_high: float
    se: float
    n_boot: int
    block_size: int
    method: str = "block"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def bootstrap_statistic(
    values: np.ndarray,
    statistic,
    *,
    n_boot: int = 1000,
    block_size: int = 1,
    seed: int = 42,
    alpha: float = 0.05,
) -> BootstrapResult:
    """Block bootstrap CI for a scalar statistic of a time-ordered array."""
    x = np.asarray(values, dtype=float)
    est = float(statistic(x))
    rng = np.random.default_rng(seed)
    n = len(x)
    samples = []
    for _ in range(n_boot):
        if block_size <= 1:
            idx = rng.integers(0, n, size=n)
        else:
            n_blocks = int(np.ceil(n / block_size))
            starts = rng.integers(0, max(1, n - block_size + 1), size=n_blocks)
            idx = np.concatenate([np.arange(s, min(n, s + block_size)) for s in starts])
            if len(idx) < n:
                idx = np.concatenate([idx, rng.integers(0, n, size=n - len(idx))])
            idx = idx[:n]
        samples.append(float(statistic(x[idx])))
    arr = np.asarray(samples)
    lo, hi = np.quantile(arr, [alpha / 2, 1 - alpha / 2])
    return BootstrapResult(
        estimate=est, ci_low=float(lo), ci_high=float(hi),
        se=float(np.std(arr, ddof=1)), n_boot=n_boot, block_size=block_size,
    )


def bootstrap_metric_ci(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    metric,
    *,
    n_boot: int = 500,
    block_size: int = 12,
    seed: int = 42,
) -> BootstrapResult:
    """Block-bootstrap CI for a metric over ordered observations."""
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    return bootstrap_statistic(
        np.arange(len(yt)), lambda idx: metric(yt[idx.astype(int)], yp[idx.astype(int)]),
        n_boot=n_boot, block_size=block_size, seed=seed,
    )


def regression_diagnostics(y_true: np.ndarray, y_pred: np.ndarray, X: np.ndarray | None = None) -> dict[str, Any]:
    """Residual diagnostics: normality, heteroscedasticity, autocorrelation, VIF."""
    y = np.asarray(y_true, dtype=float)
    p = np.asarray(y_pred, dtype=float)
    r = y - p
    out: dict[str, Any] = {
        "n": int(len(y)), "mean_residual": float(np.mean(r)), "std_residual": float(np.std(r, ddof=1)),
    }
    if len(r) >= 3:
        out["shapiro"] = {"statistic": float(sps.shapiro(r[:5000]).statistic),
                          "pvalue": float(sps.shapiro(r[:5000]).pvalue)}
    # Durbin-Watson on ordered residuals
    if len(r) > 2:
        out["durbin_watson"] = float(np.sum(np.diff(r) ** 2) / max(np.sum(r ** 2), 1e-30))
    # Breusch-Pagan on squared residuals against fitted values
    if len(r) > 10:
        try:
            import statsmodels.api as sm
            Xbp = sm.add_constant(p)
            bp = sm.stats.diagnostic.het_breuschpagan(r ** 2, Xbp)
            out["breusch_pagan"] = {"lm": float(bp[0]), "pvalue": float(bp[1])}
        except Exception as exc:  # pragma: no cover
            out["breusch_pagan_error"] = str(exc)
    if X is not None:
        try:
            from statsmodels.stats.outliers_influence import variance_inflation_factor
            import statsmodels.api as sm
            Xc = sm.add_constant(np.asarray(X, dtype=float))
            out["vif_max"] = float(max(
                variance_inflation_factor(Xc, i) for i in range(1, Xc.shape[1])
                if np.isfinite(variance_inflation_factor(Xc, i))
            ))
        except Exception:
            pass
    return out


def effect_size_cohens_d(a: Iterable[float], b: Iterable[float]) -> float:
    """Cohen's d (pooled SD)."""
    x, y = np.asarray(list(a), float), np.asarray(list(b), float)
    nx, ny = len(x), len(y)
    if nx < 2 or ny < 2:
        return float("nan")
    sp = np.sqrt(((nx - 1) * x.var(ddof=1) + (ny - 1) * y.var(ddof=1)) / (nx + ny - 2))
    return float((x.mean() - y.mean()) / max(sp, 1e-30))


def automatic_vif_flag(corr: pd.DataFrame, threshold: float = 10.0) -> list[str]:
    """Return variable names whose VIF (diagonal inverse) exceeds threshold."""
    try:
        R = corr.to_numpy(dtype=float)
        inv = np.linalg.pinv(R)
        vif = np.diag(inv)
        return [str(corr.columns[i]) for i, v in enumerate(vif) if np.isfinite(v) and v > threshold]
    except Exception:
        return []
