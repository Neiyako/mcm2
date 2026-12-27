#!/usr/bin/env python3
"""Generate all paper figures for the E-2026-CWS stress test."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from common import (DATA, FIG, OUT, VAL, RH_LABELS, TARGET, clean, load_all, save_json)

from mcm2 import plotting

plotting.set_style()
FIG.mkdir(parents=True, exist_ok=True)


def read_json(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def load_outputs():
    out = {}
    out["audit"] = read_json("data_audit.json")
    out["fidelity"] = pd.read_csv(OUT / "fidelity_by_variable.csv")
    out["acf"] = pd.read_csv(OUT / "acf_profile.csv")
    out["sim_verdicts"] = pd.read_csv(OUT / "simulator_quality_verdicts.csv")
    out["comp"] = pd.read_csv(OUT / "model_competition.csv")
    out["ceilings"] = read_json("ceiling.json")
    out["best"] = read_json("best_model.json")
    out["bootstrap"] = read_json("bootstrap_ci.json")
    out["total_error"] = json.loads((VAL / "total_error.json").read_text(encoding="utf-8"))
    out["region"] = read_json("region_totals.json")
    out["mix"] = pd.read_csv(OUT / "mix_arms.csv")
    out["budget"] = read_json("budget_decision.json")
    out["resid_rh"] = pd.read_csv(VAL / "residual_by_rh.csv")
    out["conformal"] = pd.read_csv(VAL / "conformal.csv")
    out["ablation"] = pd.read_csv(VAL / "ablation.csv")
    out["loo"] = pd.read_csv(OUT / "loo_station.csv")
    out["block_sens"] = pd.read_csv(VAL / "sensitivity_block_size.csv")
    out["hold"] = pd.read_parquet(OUT / "holdout_predictions_best.parquet")
    out["monthly"] = pd.read_csv(OUT / "monthly_climatology.csv")
    return out


def fig_data_overview(o):
    a = o["audit"]["tables"]
    names = list(a.keys())
    fill = [a[k]["fill_pct"] for k in names]
    qc0 = [a[k]["qc_zero_pct"] for k in names]
    fig, ax = plt.subplots(figsize=(4.8, 2.8))
    x = np.arange(len(names)); w = 0.36
    ax.bar(x - w / 2, fill, w, label="zero-fill rows (%)", color=plotting.PALETTE["red"])
    ax.bar(x + w / 2, qc0, w, label="q_c = 0 rows (%)", color=plotting.PALETTE["blue"])
    ax.set_xticks(x, ["real 2019-22", "holdout 2023", "simulator 2015-18"])
    ax.set_ylabel("share of rows (%)"); ax.legend(); ax.set_title("Data audit overview", loc="left")
    return plotting.save_figure(fig, FIG / "fig01_data_overview")


def fig_fidelity(o):
    fid = o["fidelity"]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.8))
    labels = {"air_temp_K": "T", "specific_humidity_kgkg": "q", "rel_humidity_pct": "RH",
              "u_wind_ms": "u", "v_wind_ms": "v", "omega_Pas": "w"}
    x = np.arange(len(fid)); names = [labels.get(v, v) for v in fid.variable]
    axes[0].bar(x, fid.ks, color=plotting.PALETTE["blue"])
    axes[0].axhline(0.05, color=plotting.PALETTE["red"], ls="--", lw=1, label="KS threshold 0.05")
    axes[0].set_xticks(x, names); axes[0].set_ylabel("KS statistic"); axes[0].legend(); axes[0].set_title("(a) KS distance", loc="left")
    axes[1].bar(x, fid.wasserstein_over_sigma, color=plotting.PALETTE["teal"])
    axes[1].axhline(0.10, color=plotting.PALETTE["red"], ls="--", lw=1, label="W/σ threshold 0.10")
    axes[1].set_xticks(x, names); axes[1].set_ylabel("Wasserstein / σ"); axes[1].legend(); axes[1].set_title("(b) Normalised Wasserstein", loc="left")
    fig.tight_layout()
    return plotting.save_figure(fig, FIG / "fig02_simulator_fidelity")


def fig_acf(o):
    acf = o["acf"]
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.5), sharey=True)
    labels = {"air_temp_K": "T", "rel_humidity_pct": "RH", "omega_Pas": "w"}
    for ax, var in zip(axes, ["air_temp_K", "rel_humidity_pct", "omega_Pas"]):
        d = acf[acf.variable == var]
        ax.plot(d.lag, d.acf_real_nonfill, marker="o", ms=3, color=plotting.PALETTE["blue"], label="real")
        ax.plot(d.lag, d.acf_sim_nonfill, marker="s", ms=3, ls="--", color=plotting.PALETTE["amber"], label="simulator")
        ax.set_title(labels[var], loc="left"); ax.set_xlabel("lag (6 h)")
    axes[0].set_ylabel("autocorrelation"); axes[0].legend()
    fig.suptitle("Temporal memory: real vs historical simulator", x=0.01, ha="left", fontsize=10)
    fig.tight_layout()
    return plotting.save_figure(fig, FIG / "fig03_acf")


def fig_model_comparison(o):
    comp = o["comp"].copy()
    comp = comp[comp["model"] != "mean"]
    # best per model family (over feature sets)
    agg = comp.sort_values("holdout_r2", ascending=False).drop_duplicates("model").head(6)
    fig, ax = plt.subplots(figsize=(5.8, 2.9))
    y = np.arange(len(agg))
    ax.barh(y, agg.holdout_r2, color=plotting.PALETTE["blue"], alpha=0.85, height=0.55)
    ax.axvline(o["ceilings"]["provided_clwc_holdout"], color=plotting.PALETTE["red"], ls="--", lw=1.1, label="provided ceiling 0.678")
    ax.axvline(o["ceilings"]["computed_clean_strict"], color=plotting.PALETTE["muted"], ls=":", lw=1.1, label="strict ceiling")
    ax.set_yticks(y, [f"{r.model}\n({r.feature_set})" for r in agg.itertuples()])
    ax.invert_yaxis(); ax.set_xlim(0.55, 0.72); ax.set_xlabel("holdout R² (2023)")
    for i, v in enumerate(agg.holdout_r2):
        ax.text(v + 0.001, i, f"{v:.4f}", va="center", fontsize=7)
    ax.legend(loc="lower right", fontsize=7); ax.set_title("Model competition", loc="left")
    return plotting.save_figure(fig, FIG / "fig04_model_comparison")


def fig_parity(o):
    h = o["hold"]
    yt = h[TARGET].to_numpy(float); yp = h["y_pred"].to_numpy(float)
    # clip to 99th pct for readability
    hi = float(np.quantile(yt, 0.995))
    m = (yt <= hi) & (yp <= hi)
    fig, ax = plt.subplots(figsize=(4.4, 4.0))
    ax.scatter(yt[m], yp[m], s=4, alpha=0.25, color=plotting.PALETTE["blue"], edgecolors="none")
    ax.plot([0, hi], [0, hi], ls="--", lw=1, color=plotting.PALETTE["red"])
    ax.set_xlabel("observed $q_c$ (kg kg$^{-1}$)"); ax.set_ylabel("predicted $q_c$ (kg kg$^{-1}$)")
    ax.set_title("Holdout 2023 predictions", loc="left")
    return plotting.save_figure(fig, FIG / "fig05_parity_holdout")


def fig_residual_rh(o):
    d = o["resid_rh"]
    fig, ax = plt.subplots(figsize=(5.4, 2.8))
    x = np.arange(len(d))
    ax.bar(x, d.mae, color=plotting.PALETTE["teal"], alpha=0.85)
    ax.set_xticks(x, d.stratum, rotation=20)
    ax.set_xlabel("relative humidity bin (%)"); ax.set_ylabel("MAE (kg kg$^{-1}$)")
    ax.set_title("Error stratification by RH", loc="left")
    for i, v in enumerate(d.mae):
        ax.text(i, v, f"{v:.1e}", ha="center", va="bottom", fontsize=6)
    return plotting.save_figure(fig, FIG / "fig06_residual_by_rh")


def fig_conformal(o):
    d = o["conformal"]
    labels = {"global": "global", "group:pools_all": "group-conditional"}
    rows = []
    for scheme in ["global", "group:pools_all"]:
        r = d[d.scheme == scheme]
        if len(r):
            rows.append((labels[scheme], float(r.empirical_coverage.iloc[0])))
    # group rows
    for _, r in d[d.scheme.str.startswith("group:") & (d.scheme != "group:pools_all")].iterrows():
        rows.append((r.scheme.replace("group:", "RH "), float(r.empirical_coverage)))
    fig, ax = plt.subplots(figsize=(5.8, 2.8))
    x = np.arange(len(rows))
    ax.bar(x, [v for _, v in rows], color=[plotting.PALETTE["blue"]] * 2 + [plotting.PALETTE["teal"]] * (len(rows) - 2), alpha=0.85)
    ax.axhline(0.9, color=plotting.PALETTE["red"], ls="--", lw=1, label="nominal 0.90")
    ax.set_xticks(x, [n for n, _ in rows], rotation=25, ha="right")
    ax.set_ylim(0.5, 1.02); ax.set_ylabel("empirical coverage"); ax.legend()
    ax.set_title("Split conformal coverage (test 2023)", loc="left")
    return plotting.save_figure(fig, FIG / "fig07_conformal_coverage")


def fig_totals(o):
    r = o["region"]; mon = o["monthly"]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.8))
    years = sorted(r["annual_totals_m3"])
    vals = [r["annual_totals_m3"][str(y)] / 1e7 for y in years]
    axes[0].bar([str(y) for y in years], vals, color=[plotting.PALETTE["blue"]] * 4 + [plotting.PALETTE["amber"]])
    axes[0].set_ylabel("annual total ($10^7$ m$^3$)"); axes[0].set_title("(a) Annual regional total", loc="left")
    axes[0].tick_params(axis="x", rotation=0)
    axes[1].plot(mon.month, mon["mean"] / 1e4, marker="o", ms=3, color=plotting.PALETTE["teal"])
    axes[1].set_xlabel("month"); axes[1].set_ylabel("mean $W(t)$ ($10^4$ m$^3$ / 6h)")
    axes[1].set_title("(b) Monthly climatology", loc="left")
    fig.tight_layout()
    return plotting.save_figure(fig, FIG / "fig08_region_totals")


def fig_weights(o):
    w = pd.read_csv(OUT / "cell_weights.csv")
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.2))
    levels = [600, 500, 400]
    # cell_weights saved flat 27 in order layer? we wrote np.repeat lat, tile lon with weight_share from wsum.reshape(-1) where wsum shape (3,3,3)
    for k, lev in enumerate(levels):
        ax = axes[k]
        sub = w.iloc[k * 9:(k + 1) * 9]
        grid = sub.weight_share.to_numpy().reshape(3, 3)
        im = ax.imshow(grid, cmap="cividis", origin="lower")
        ax.set_xticks([0, 1, 2], ["87.5", "90", "92.5"]); ax.set_yticks([0, 1, 2], ["27.5", "30", "32.5"])
        ax.set_title(f"{lev} hPa weight share", loc="left", fontsize=8)
        ax.grid(False)
        for i in range(3):
            for j in range(3):
                ax.text(j, i, f"{grid[i, j]:.3f}", ha="center", va="center", fontsize=6, color="white")
    fig.tight_layout()
    return plotting.save_figure(fig, FIG / "fig09_layer_weight_maps")


def fig_mix(o):
    d = o["mix"].sort_values("real_fraction")
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    ax.plot(d.real_fraction, d.total_rmse_m3 / 1e4, marker="o", lw=1.5, color=plotting.PALETTE["blue"])
    ax.set_xlabel("real-data fraction in fixed-size training set")
    ax.set_ylabel("total RMSE ($10^4$ m$^3$)")
    b = o["budget"]
    ax.set_title(f"Mix curve: δ={b['delta']:.4f}, spread={b['spread']:.4f}", loc="left")
    for _, r in d.iterrows():
        ax.annotate(r.arm, (r.real_fraction, r.total_rmse_m3 / 1e4), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=7)
    return plotting.save_figure(fig, FIG / "fig10_mix_curve")


def fig_loo(o):
    d = o["loo"].sort_values("relative_change")
    fig, ax = plt.subplots(figsize=(5.2, 2.8))
    ax.barh(np.arange(len(d)), d.relative_change * 100, color=plotting.PALETTE["amber"], alpha=0.85)
    ax.axvline(0, color=plotting.PALETTE["ink"], lw=0.8)
    ax.set_yticks(np.arange(len(d)), d.removed_station, fontsize=7); ax.invert_yaxis()
    ax.set_xlabel("change in estimated mean total (%)"); ax.set_title("Leave-one-station-out value", loc="left")
    return plotting.save_figure(fig, FIG / "fig11_loo_station")


def fig_framework(o):
    fig, ax = plotting.plot_framework(["Problem\nformalisation", "Data audit\n& simulator", "Model\ncompetition", "Independent\nvalidation", "Regional\ntotals & budget", "Paper & QA"],
                                      title="MCM 2.0 workflow applied to E-2026-CWS")
    return plotting.save_figure(fig, FIG / "fig12_framework")


def fig_ablation(o):
    d = o["ablation"]
    fig, ax = plt.subplots(figsize=(4.8, 2.4))
    ax.bar(d.dropped_group, d.rmse_delta, color=[plotting.PALETTE["red"] if v > 0 else plotting.PALETTE["teal"] for v in d.rmse_delta])
    ax.axhline(0, color=plotting.PALETTE["ink"], lw=0.8)
    ax.set_ylabel("ΔRMSE (ablated - full)"); ax.set_title("Feature-group ablation", loc="left")
    return plotting.save_figure(fig, FIG / "fig13_ablation")


def fig_block_sensitivity(o):
    d = o["block_sens"]
    fig, ax = plt.subplots(figsize=(4.6, 2.6))
    ax.plot(d.block_steps, d.r2_se, marker="o", color=plotting.PALETTE["purple"])
    ax.set_xlabel("bootstrap block length (steps)"); ax.set_ylabel("SE of holdout R²")
    ax.set_title("Block-size sensitivity", loc="left")
    return plotting.save_figure(fig, FIG / "fig14_block_sensitivity")


def main() -> int:
    o = load_outputs()
    manifest = []
    for fn in [fig_data_overview, fig_fidelity, fig_acf, fig_model_comparison, fig_parity,
               fig_residual_rh, fig_conformal, fig_totals, fig_weights, fig_mix, fig_loo,
               fig_framework, fig_ablation, fig_block_sensitivity]:
        files = fn(o)
        manifest.append({"figure": fn.__name__, "files": [str(p) for p in files]})
    save_json({"generated_by": "07_figures.py", "figures": manifest}, FIG / "manifest.json")
    print(json.dumps({"n_figures": len(manifest), "figures": [m["figure"] for m in manifest]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
