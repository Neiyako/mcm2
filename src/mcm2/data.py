"""Data loading, auditing and leakage-safe splitting."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
import pandas as pd


@dataclass
class ColumnAudit:
    name: str
    dtype: str
    n: int
    missing: int
    missing_pct: float
    n_unique: int
    min: float | None
    max: float | None
    mean: float | None
    std: float | None
    zero_count: int | None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class AuditReport:
    rows: int
    columns: int
    memory_mb: float
    duplicate_rows: int
    columns_audit: list[ColumnAudit]
    issues: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "rows": self.rows,
            "columns": self.columns,
            "memory_mb": round(self.memory_mb, 2),
            "duplicate_rows": self.duplicate_rows,
            "columns_audit": [c.to_dict() for c in self.columns_audit],
            "issues": self.issues,
        }

    def summary(self) -> str:
        lines = [f"rows={self.rows} cols={self.columns} dup={self.duplicate_rows}"]
        for c in self.columns_audit:
            if c.missing:
                lines.append(f"  {c.name}: missing={c.missing} ({c.missing_pct:.2f}%)")
        for issue in self.issues:
            lines.append(f"  ISSUE {issue.get('type')}: {issue.get('detail')}")
        return "\n".join(lines)


def load_csv(path: str | Path, **kwargs: Any) -> pd.DataFrame:
    """Load a CSV with sensible defaults (UTF-8, no index)."""
    return pd.read_csv(path, **kwargs)


def _numeric_stats(s: pd.Series) -> tuple[float | None, float | None, float | None, float | None, int | None]:
    if not pd.api.types.is_numeric_dtype(s):
        return None, None, None, None, None
    x = s.to_numpy(dtype=float)
    finite = x[np.isfinite(x)]
    if finite.size == 0:
        return None, None, None, None, int(np.sum(x == 0))
    return (
        float(np.min(finite)), float(np.max(finite)),
        float(np.mean(finite)), float(np.std(finite)),
        int(np.sum(finite == 0)),
    )


def audit_dataframe(
    df: pd.DataFrame,
    *,
    ranges: Mapping[str, tuple[float, float]] | None = None,
    id_columns: Sequence[str] = (),
) -> AuditReport:
    """Audit shape, missingness, duplicates, ranges and constant columns.

    ``ranges`` maps column -> (low, high); values outside are reported as
    ``out_of_range`` issues (not modified).
    """
    cols: list[ColumnAudit] = []
    for name in df.columns:
        s = df[name]
        mn, mx, mean, std, zeros = _numeric_stats(s)
        miss = int(s.isna().sum())
        cols.append(ColumnAudit(
            name=name,
            dtype=str(s.dtype),
            n=int(len(s)),
            missing=miss,
            missing_pct=100.0 * miss / max(len(s), 1),
            n_unique=int(s.nunique(dropna=True)),
            min=mn, max=mx, mean=mean, std=std, zero_count=zeros,
        ))
    dup = int(df.duplicated().sum()) if not id_columns else int(df.duplicated(subset=list(id_columns)).sum())
    issues: list[dict[str, Any]] = []
    if dup:
        issues.append({"type": "duplicate_rows", "detail": f"{dup} duplicate rows", "severity": "warn"})
    for name in df.columns:
        if df[name].nunique(dropna=True) <= 1:
            issues.append({"type": "constant_column", "column": name, "detail": "only one unique value", "severity": "warn"})
    if ranges:
        for name, (lo, hi) in ranges.items():
            if name in df.columns:
                x = pd.to_numeric(df[name], errors="coerce")
                bad = int(((x < lo) | (x > hi)).sum())
                if bad:
                    issues.append({
                        "type": "out_of_range", "column": name,
                        "detail": f"{bad} rows outside [{lo}, {hi}]", "severity": "warn",
                    })
    return AuditReport(
        rows=int(len(df)), columns=int(df.shape[1]),
        memory_mb=float(df.memory_usage(deep=True).sum() / 1e6),
        duplicate_rows=dup, columns_audit=cols, issues=issues,
    )


def detect_fill_values(
    df: pd.DataFrame,
    conditions: Mapping[str, float],
    *,
    require_normal: Mapping[str, tuple[float, float]] | None = None,
) -> pd.Series:
    """Return boolean mask of rows matching suspicious fill patterns.

    ``conditions`` maps column -> exact value (e.g. ``{"q": 0, "rh": 0}``).
    ``require_normal`` maps column -> (low, high) that must hold simultaneously
    (e.g. temperature normal), which makes the pattern a fill rather than a
    physically plausible dry state.
    """
    mask = pd.Series(True, index=df.index)
    for col, val in conditions.items():
        mask &= df[col].to_numpy() == val
    if require_normal:
        for col, (lo, hi) in require_normal.items():
            x = pd.to_numeric(df[col], errors="coerce")
            mask &= ((x >= lo) & (x <= hi)).fillna(False)
    return mask


def thermodynamic_consistency(
    t_k: np.ndarray,
    q: np.ndarray,
    p_pa: np.ndarray,
    rh_pct: np.ndarray,
    *,
    rh_tol_pct: float = 1.0,
) -> dict[str, Any]:
    """Check RH = 100 e / e_s with Bolton (1980) saturation vapour pressure.

    Returns error statistics and masks for supersaturation / inconsistency.
    """
    tc = t_k - 273.15
    es = 611.2 * np.exp(17.67 * tc / (tc + 243.5))
    e = q * p_pa / (0.622 + 0.378 * q)
    rh_calc = 100.0 * e / np.maximum(es, 1e-12)
    err = rh_pct - rh_calc
    supersat = rh_pct > 100.0
    qs = 0.622 * es / np.maximum(p_pa - 0.378 * es, 1e-6)
    qs_exceed = q > 1.0 * qs
    return {
        "n": int(len(rh_pct)),
        "rh_error_mean": float(np.nanmean(err)),
        "rh_error_mae": float(np.nanmean(np.abs(err))),
        "rh_error_max_abs": float(np.nanmax(np.abs(err))),
        "inconsistent_gt_tol": int(np.nansum(np.abs(err) > rh_tol_pct)),
        "supersaturated": int(np.nansum(supersat)),
        "q_above_qs": int(np.nansum(qs_exceed)),
    }


def check_columns(df: pd.DataFrame, required: Sequence[str]) -> list[str]:
    """Return the list of required columns missing from ``df``."""
    return [c for c in required if c not in df.columns]


def time_split_masks(
    df: pd.DataFrame,
    time_col: str,
    *,
    train_end: str,
    val_end: str,
    test_start: str,
    test_end: str,
) -> dict[str, pd.Series]:
    """Leakage-safe chronological split by timestamp (inclusive boundaries)."""
    ts = pd.to_datetime(df[time_col])
    tr_end, va_end = pd.Timestamp(train_end), pd.Timestamp(val_end)
    te_start, te_end = pd.Timestamp(test_start), pd.Timestamp(test_end)
    if not (tr_end < va_end < te_start <= te_end):
        raise ValueError("split boundaries must satisfy train_end < val_end < test_start <= test_end")
    return {
        "train": ts <= tr_end,
        "val": (ts > tr_end) & (ts <= va_end),
        "test": (ts >= te_start) & (ts <= te_end),
        "holdout": ts >= te_start,
    }


def block_bootstrap_indices(
    n: int,
    n_boot: int,
    block_size: int,
    *,
    seed: int = 42,
) -> np.ndarray:
    """Return ``(n_boot, n)`` block-bootstrap index matrix for a sequence."""
    if block_size < 1:
        raise ValueError("block_size must be >= 1")
    rng = np.random.default_rng(seed)
    n_blocks = int(np.ceil(n / block_size))
    max_start = max(1, n - block_size + 1)
    out = np.empty((n_boot, n_blocks * block_size), dtype=np.int64)
    for b in range(n_boot):
        starts = rng.integers(0, max_start, size=n_blocks)
        idx = np.concatenate([np.arange(s, s + block_size) for s in starts])[:n]
        out[b] = idx[:n] if idx.size >= n else np.pad(idx, (0, n - idx.size), mode="wrap")
    return out[:, :n]


def read_table_any(path: str | Path) -> pd.DataFrame:
    """Read csv/parquet/tsv based on suffix."""
    p = Path(path)
    suffix = p.suffix.lower()
    if suffix == ".parquet":
        return pd.read_parquet(p)
    if suffix in {".tsv", ".txt"}:
        return pd.read_csv(p, sep="\t")
    return pd.read_csv(p)
