"""Publication-grade scientific plotting with a unified visual language.

Design rules
------------
* One typographic system: sans-serif, base 9-10 pt, consistent hierarchy.
* Thin axes/ticks, no top/right spines unless needed.
* Colorblind-safe, low-chroma palette; grayscale-safe via linestyle/markers.
* 300-dpi PNG + vector PDF; all figures regenerated from code.
* Every figure is a function returning ``(fig, axes)``; ``save_figure`` handles export.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib import rcParams
import matplotlib.ticker as mticker

# Colorblind-safe / low-chroma palette
PALETTE = {
    "ink": "#1f2933",
    "muted": "#6b7280",
    "grid": "#d9dee5",
    "blue": "#3b6ea5",
    "teal": "#2a9d8f",
    "amber": "#d99a3d",
    "red": "#b5524c",
    "purple": "#7b6ca8",
    "green": "#5b8c5a",
    "light": "#eef1f4",
}
CYCLE = [PALETTE[k] for k in ("blue", "amber", "teal", "red", "purple", "green")]


def set_style(*, font_size: float = 9.5, cjk: bool = False) -> None:
    """Apply the MCM 2.0 figure style globally."""
    family = ["DejaVu Sans", "Noto Sans CJK SC", "Source Han Sans SC", "WenQuanYi Zen Hei"] if cjk else ["DejaVu Sans", "Noto Sans CJK SC"]
    rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": family,
        "font.size": font_size,
        "axes.titlesize": font_size + 1,
        "axes.labelsize": font_size,
        "xtick.labelsize": font_size - 1,
        "ytick.labelsize": font_size - 1,
        "legend.fontsize": font_size - 1,
        "axes.edgecolor": PALETTE["ink"],
        "axes.labelcolor": PALETTE["ink"],
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": PALETTE["grid"],
        "grid.linewidth": 0.6,
        "grid.alpha": 0.8,
        "xtick.color": PALETTE["ink"],
        "ytick.color": PALETTE["ink"],
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.width": 0.7,
        "ytick.major.width": 0.7,
        "legend.frameon": False,
        "figure.dpi": 120,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.08,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.prop_cycle": plt.cycler(color=CYCLE),
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })


def save_figure(fig: plt.Figure, path: str | Path, *, formats: Sequence[str] = ("png", "pdf"), close: bool = True) -> list[Path]:
    """Save a figure in the requested formats; return written paths."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    out = []
    for fmt in formats:
        fp = p.with_suffix("." + fmt)
        fig.savefig(fp, format=fmt)
        out.append(fp)
    if close:
        plt.close(fig)
    return out


def _label(ax: plt.Axes, xlabel: str = "", ylabel: str = "", title: str = "") -> None:
    if xlabel: ax.set_xlabel(xlabel)
    if ylabel: ax.set_ylabel(ylabel)
    if title: ax.set_title(title, loc="left")


def plot_distribution(values: Sequence[float], *, bins: int = 40, xlabel: str = "value",
                      title: str = "Distribution", ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    if ax is None:
        fig, ax = plt.subplots(figsize=(4.6, 3.0))
    else:
        fig = ax.figure
    v = np.asarray(values, float)
    v = v[np.isfinite(v)]
    ax.hist(v, bins=bins, color=PALETTE["blue"], alpha=0.75, edgecolor="white", linewidth=0.5)
    ax.axvline(np.median(v), color=PALETTE["red"], lw=1.2, ls="--", label=f"median={np.median(v):.3g}")
    ax.legend()
    _label(ax, xlabel, "count", title)
    return fig, ax


def plot_correlation_heatmap(corr: np.ndarray | Any, labels: Sequence[str] | None = None, *,
                             title: str = "Correlation", ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    if ax is None:
        fig, ax = plt.subplots(figsize=(5.2, 4.4))
    else:
        fig = ax.figure
    c = np.asarray(corr, float)
    n = c.shape[0]
    if labels is None:
        labels = [f"x{i+1}" for i in range(n)]
    im = ax.imshow(c, vmin=-1, vmax=1, cmap="RdBu_r", aspect="equal")
    for i in range(n):
        for j in range(n):
            ax.text(j, i, f"{c[i, j]:.2f}", ha="center", va="center", fontsize=7,
                    color="white" if abs(c[i, j]) > 0.6 else PALETTE["ink"])
    ax.set_xticks(range(n), labels, rotation=45, ha="right")
    ax.set_yticks(range(n), labels)
    ax.grid(False)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="Pearson r")
    ax.set_title(title, loc="left")
    return fig, ax


def plot_regression_fit(y_true: np.ndarray, y_pred: np.ndarray, *, title: str = "Observed vs predicted",
                        xlabel: str = "Observed", ylabel: str = "Predicted", ax: plt.Axes | None = None,
                        max_points: int = 4000, seed: int = 0) -> tuple[plt.Figure, plt.Axes]:
    if ax is None:
        fig, ax = plt.subplots(figsize=(4.5, 4.2))
    else:
        fig = ax.figure
    yt, yp = np.asarray(y_true, float), np.asarray(y_pred, float)
    if len(yt) > max_points:
        rng = np.random.default_rng(seed); idx = rng.choice(len(yt), max_points, replace=False)
        yt, yp = yt[idx], yp[idx]
    ax.scatter(yt, yp, s=5, alpha=0.35, color=PALETTE["blue"], edgecolors="none", label="samples")
    lo, hi = float(min(yt.min(), yp.min())), float(max(yt.max(), yp.max()))
    ax.plot([lo, hi], [lo, hi], ls="--", lw=1.1, color=PALETTE["red"], label="1:1")
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    ax.legend(loc="upper left")
    _label(ax, xlabel, ylabel, title)
    return fig, ax


def plot_residuals(y_true: np.ndarray, y_pred: np.ndarray, *, xlabel: str = "Predicted",
                   title: str = "Residual diagnostics", ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    if ax is None:
        fig, ax = plt.subplots(figsize=(4.8, 3.0))
    else:
        fig = ax.figure
    yt, yp = np.asarray(y_true, float), np.asarray(y_pred, float)
    r = yt - yp
    ax.scatter(yp, r, s=5, alpha=0.25, color=PALETTE["teal"], edgecolors="none")
    ax.axhline(0, color=PALETTE["red"], lw=1.0, ls="--")
    ax.set_ylim(np.quantile(r, 0.005), np.quantile(r, 0.995))
    _label(ax, xlabel, "residual (true - pred)", title)
    return fig, ax


def plot_timeseries(t: Sequence[Any], series: dict[str, Sequence[float]], *, xlabel: str = "time",
                    ylabel: str = "value", title: str = "Time series", ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    if ax is None:
        fig, ax = plt.subplots(figsize=(7.2, 2.9))
    else:
        fig = ax.figure
    x = np.arange(len(next(iter(series.values())))) if t is None else t
    for name, y in series.items():
        ax.plot(x, y, lw=1.2, label=name)
    ax.legend(ncol=min(3, len(series)))
    _label(ax, xlabel, ylabel, title)
    return fig, ax


def plot_uncertainty(x: Sequence[float], mean: Sequence[float], lower: Sequence[float],
                     upper: Sequence[float], *, label: str = "mean", xlabel: str = "x",
                     ylabel: str = "y", title: str = "Uncertainty", ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    if ax is None:
        fig, ax = plt.subplots(figsize=(5.6, 3.0))
    else:
        fig = ax.figure
    xs = np.asarray(x, float); m = np.asarray(mean, float)
    ax.fill_between(xs, lower, upper, color=PALETTE["blue"], alpha=0.18, label="95% interval")
    ax.plot(xs, m, color=PALETTE["blue"], lw=1.4, label=label)
    ax.legend()
    _label(ax, xlabel, ylabel, title)
    return fig, ax


def plot_model_comparison(names: Sequence[str], values: Sequence[float], *, errors: Sequence[float] | None = None,
                          metric: str = "RMSE", title: str = "Model comparison", ax: plt.Axes | None = None,
                          lower_is_better: bool = True) -> tuple[plt.Figure, plt.Axes]:
    if ax is None:
        fig, ax = plt.subplots(figsize=(5.4, 2.8))
    else:
        fig = ax.figure
    y = np.arange(len(names))
    vals = np.asarray(values, float)
    ax.barh(y, vals, xerr=errors, color=PALETTE["blue"], alpha=0.85, height=0.55, capsize=2)
    ax.set_yticks(y, names)
    ax.invert_yaxis()
    for i, v in enumerate(vals):
        ax.text(v, i, f" {v:.3g}", va="center", fontsize=7)
    ax.set_xlabel(metric + (" (lower is better)" if lower_is_better else " (higher is better)"))
    ax.set_title(title, loc="left")
    return fig, ax


def plot_sensitivity(x: Sequence[float], y: Sequence[float], *, title: str = "Sensitivity",
                     xlabel: str = "parameter", ylabel: str = "metric", ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    if ax is None:
        fig, ax = plt.subplots(figsize=(5.0, 2.8))
    else:
        fig = ax.figure
    ax.plot(x, y, marker="o", ms=3.5, lw=1.3, color=PALETTE["amber"])
    ax.set_xlabel(xlabel); ax.set_ylabel(ylabel); ax.set_title(title, loc="left")
    return fig, ax


def plot_ablation(groups: Sequence[str], deltas: Sequence[float], *, title: str = "Ablation (drop-one-group)",
                  xlabel: str = "ΔRMSE when group removed", ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    if ax is None:
        fig, ax = plt.subplots(figsize=(5.2, 2.8))
    else:
        fig = ax.figure
    y = np.arange(len(groups)); d = np.asarray(deltas, float)
    colors = [PALETTE["red"] if v > 0 else PALETTE["teal"] for v in d]
    ax.barh(y, d, color=colors, alpha=0.85, height=0.55)
    ax.axvline(0, color=PALETTE["ink"], lw=0.8)
    ax.set_yticks(y, groups); ax.invert_yaxis()
    ax.set_xlabel(xlabel); ax.set_title(title, loc="left")
    return fig, ax


def plot_spatial_grid(lon: Sequence[float], lat: Sequence[float], field: np.ndarray, *,
                      title: str = "Spatial field", label: str = "value", ax: plt.Axes | None = None,
                      cmap: str = "viridis") -> tuple[plt.Figure, plt.Axes]:
    if ax is None:
        fig, ax = plt.subplots(figsize=(4.6, 3.8))
    else:
        fig = ax.figure
    f = np.asarray(field, float)
    im = ax.pcolormesh(lon, lat, f, shading="auto", cmap=cmap)
    ax.scatter(np.tile(lon, len(lat)), np.repeat(lat, len(lon)), s=10, c=PALETTE["ink"], marker="o", alpha=0.6, label="stations")
    ax.set_xlabel("longitude (°E)"); ax.set_ylabel("latitude (°N)")
    ax.set_title(title, loc="left")
    fig.colorbar(im, ax=ax, label=label, fraction=0.046, pad=0.04)
    ax.legend(loc="lower right")
    return fig, ax


def plot_contour(x: np.ndarray, y: np.ndarray, z: np.ndarray, *, title: str = "Contour",
                 xlabel: str = "x", ylabel: str = "y", ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    if ax is None:
        fig, ax = plt.subplots(figsize=(4.8, 3.6))
    else:
        fig = ax.figure
    cs = ax.contourf(x, y, z, levels=15, cmap="cividis")
    ax.contour(x, y, z, levels=7, colors="white", linewidths=0.4, alpha=0.7)
    fig.colorbar(cs, ax=ax, label="z")
    ax.set_xlabel(xlabel); ax.set_ylabel(ylabel); ax.set_title(title, loc="left")
    return fig, ax


def plot_surface3d(x: np.ndarray, y: np.ndarray, z: np.ndarray, *, title: str = "3D surface") -> tuple[plt.Figure, Any]:
    fig = plt.figure(figsize=(5.2, 4.0))
    ax = fig.add_subplot(111, projection="3d")
    X, Y = np.meshgrid(x, y)
    ax.plot_surface(X, Y, z, cmap="cividis", linewidth=0, antialiased=True, alpha=0.9)
    ax.set_xlabel("x"); ax.set_ylabel("y"); ax.set_zlabel("z")
    ax.set_title(title, loc="left")
    return fig, ax


def _box(ax, x, y, w, h, text, *, face="#eef1f4", edge="#3b6ea5", fontsize=8.5):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.015,rounding_size=0.025",
                           linewidth=0.9, edgecolor=edge, facecolor=face, zorder=2)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize,
            color=PALETTE["ink"], wrap=True, zorder=3)


def _arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9,
                                 linewidth=0.9, color=PALETTE["muted"], zorder=1))


def plot_framework(stages: Sequence[str], *, title: str = "Research framework", ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    """Horizontal research framework with stages and feedback arrow."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(7.2, 2.0))
    else:
        fig = ax.figure
    n = len(stages)
    w = 0.8 / n * 0.86
    for i, s in enumerate(stages):
        x = 0.05 + i * (0.9 / n)
        _box(ax, x, 0.35, w, 0.32, s, face="#eef1f4")
        if i < n - 1:
            _arrow(ax, x + w, 0.51, x + 0.9 / n + 0.01, 0.51)
    ax.annotate("", xy=(0.95, 0.22), xytext=(0.05, 0.22),
                arrowprops=dict(arrowstyle="-|>", color=PALETTE["muted"], lw=0.8, linestyle="--"))
    ax.text(0.5, 0.10, "validation & feedback", ha="center", fontsize=7.5, color=PALETTE["muted"])
    ax.set_xlim(0, 1); ax.set_ylim(0, 0.85); ax.axis("off")
    ax.set_title(title, loc="left")
    return fig, ax


def plot_pipeline(steps: Sequence[str], *, title: str = "Technical route", ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    """Vertical pipeline for technical routes."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(3.8, 0.62 * len(steps) + 0.5))
    else:
        fig = ax.figure
    n = len(steps)
    for i, s in enumerate(steps):
        y = 1 - (i + 1) / (n + 0.35)
        _box(ax, 0.12, y, 0.76, 0.52 / (n + 0.35), s)
        if i < n - 1:
            y2 = 1 - (i + 2) / (n + 0.35) + 0.52 / (n + 0.35)
            _arrow(ax, 0.5, y, 0.5, y2)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.set_title(title, loc="left")
    return fig, ax


def plot_flowchart(steps: Sequence[str], *, title: str = "Algorithm flowchart", ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    """Simple vertical algorithm flowchart with decision diamond support using '?' suffix."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(4.2, 0.58 * len(steps) + 0.6))
    else:
        fig = ax.figure
    n = len(steps)
    for i, s in enumerate(steps):
        y = 1 - (i + 1) / (n + 0.35)
        h = 0.5 / (n + 0.35)
        if s.endswith("?"):
            cx, cy = 0.5, y + h / 2
            from matplotlib.patches import Polygon
            ax.add_patch(Polygon([[cx, cy + h], [cx + 0.32, cy], [cx, cy - h * 0.2], [cx - 0.32, cy]],
                                 closed=True, facecolor="#fff4e0", edgecolor=PALETTE["amber"], lw=0.9))
            ax.text(cx, cy, s, ha="center", va="center", fontsize=8)
        else:
            _box(ax, 0.16, y, 0.68, h * 1.4, s)
        if i < n - 1:
            _arrow(ax, 0.5, y, 0.5, y - h * 0.9)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.set_title(title, loc="left")
    return fig, ax


def plot_model_structure(nodes: Sequence[str], edges: Sequence[tuple[int, int]], *, title: str = "Model structure",
                         ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    """Layered model-structure diagram (left to right)."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(6.8, 3.2))
    else:
        fig = ax.figure
    n = len(nodes)
    xs = np.linspace(0.12, 0.88, n)
    for i, node in enumerate(nodes):
        _box(ax, xs[i] - 0.085, 0.42, 0.17, 0.22, node, face="#eaf2f7")
    for a, b in edges:
        _arrow(ax, xs[a] + 0.085, 0.53, xs[b] - 0.085, 0.53)
    ax.set_xlim(0, 1); ax.set_ylim(0.2, 0.85); ax.axis("off")
    ax.set_title(title, loc="left")
    return fig, ax


def plot_pareto(front_x: Sequence[float], front_y: Sequence[float], *, xlabel: str = "objective 1",
                ylabel: str = "objective 2", title: str = "Pareto frontier", ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    if ax is None:
        fig, ax = plt.subplots(figsize=(4.6, 3.2))
    else:
        fig = ax.figure
    ax.plot(front_x, front_y, marker="o", ms=4, lw=1.3, color=PALETTE["teal"])
    ax.set_xlabel(xlabel); ax.set_ylabel(ylabel); ax.set_title(title, loc="left")
    return fig, ax


def plot_calibration(y_true: np.ndarray, y_pred: np.ndarray, *, bins: int = 10, title: str = "Calibration",
                     ax: plt.Axes | None = None) -> tuple[plt.Figure, plt.Axes]:
    """Observed-vs-predicted decile calibration."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(4.2, 3.4))
    else:
        fig = ax.figure
    yt = np.asarray(y_true, float); yp = np.asarray(y_pred, float)
    q = np.quantile(yp, np.linspace(0, 1, bins + 1))
    idx = np.unique(np.clip(np.digitize(yp, q[1:-1]), 0, bins - 1))
    mx, my = [], []
    for b in idx:
        m = np.digitize(yp, q[1:-1]) == b
        if m.sum() > 0:
            mx.append(float(yp[m].mean())); my.append(float(yt[m].mean()))
    ax.plot([min(mx), max(mx)], [min(mx), max(mx)], ls="--", lw=1, color=PALETTE["red"])
    ax.plot(mx, my, marker="o", lw=1.3, color=PALETTE["blue"])
    ax.set_xlabel("mean predicted"); ax.set_ylabel("mean observed"); ax.set_title(title, loc="left")
    return fig, ax
