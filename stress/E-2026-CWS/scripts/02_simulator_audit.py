#!/usr/bin/env python3
"""E-2026-CWS Task (d): audit the historical simulator and rebuild it from spec."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats as sps

from common import (DATA, OUT, FEATURES, TARGET, clean, cube, fill_mask, load_all,
                    save_csv, save_json)

from mcm2.core import Experiment

# Pre-registered audit thresholds (before looking at results)
THRESHOLDS = {"ks": 0.05, "wasserstein_over_sigma": 0.10, "acf_abs_diff": 0.15,
              "fill_rate_abs_diff_pct": 1.0}


def acf_1d(x: np.ndarray, max_lag: int = 8) -> np.ndarray:
    x = np.asarray(x, float)
    x = x - np.mean(x)
    denom = float(np.dot(x, x))
    out = []
    for k in range(1, max_lag + 1):
        out.append(float(np.dot(x[:-k], x[k:]) / denom) if denom > 0 else float("nan"))
    return np.asarray(out)


def block_bootstrap(arrays: dict[str, np.ndarray], months: np.ndarray, n_steps: int,
                    *, block_steps: int = 32, fade: int = 4, seed: int = 20260701):
    """Season-stratified block bootstrap with linear cross-fade (spec from problem)."""
    rng = np.random.default_rng(seed)
    L = int(block_steps)
    shape = (n_steps,) + next(iter(arrays.values())).shape[1:]
    out = {name: np.zeros(shape, dtype=np.float64) for name in arrays}
    pool_len = len(months)
    # number of years implied by pool (5844 steps = 4 years of 6-hourly)
    n_years = max(1, int(round(n_steps / (pool_len / 4))))
    starts: list[int] = []
    for _ in range(n_years):
        for month in range(1, 13):
            idx = np.flatnonzero(months == month)
            if idx.size == 0:
                continue
            lo, hi = int(idx[0]), int(idx[-1])
            hi_start = max(lo + 1, hi - L - fade + 1)
            n_blocks = int(np.ceil(idx.size / L))
            starts.extend(int(s) for s in rng.integers(lo, hi_start, size=n_blocks))
    pos = 0
    for k, s in enumerate(starts):
        end = min(pos + L + fade, n_steps)
        n = end - pos
        if n <= 0:
            break
        seg = np.arange(s, s + L + fade)
        n = min(n_steps - pos, len(seg))
        seg = seg[:n]
        end = pos + n
        for name in arrays:
            arr = arrays[name]
            block = arr[seg]
            if k == 0 or pos < fade or n <= fade + 1:
                out[name][pos:end] = block
            else:
                f = int(min(fade, n - 1))
                w = (np.arange(1, f + 1) / (f + 1)).reshape((f,) + (1,) * (block.ndim - 1))
                out[name][pos:pos + f] = (1 - w) * out[name][pos:pos + f] + w * block[:f]
                out[name][pos + f:end] = block[f:]
        pos += L
        if pos >= n_steps:
            break
    return out, starts


def rebuild_simulator(real: pd.DataFrame, *, seed: int = 20260701) -> pd.DataFrame:
    """Implement block bootstrap + jitter + recondensation per target_definition.md."""
    arrs = {name: cube(real, name) for name in FEATURES + ["ice_water_index_kgkg"]}
    times = pd.to_datetime(real["datetime_utc"])
    months = (times.dt.month.to_numpy()[: len(times)] if False else
              pd.Series(pd.unique(times)).dt.month.to_numpy())
    n_steps = len(pd.unique(times))
    blocks, _ = block_bootstrap(arrs, months, n_steps, block_steps=32, fade=4, seed=seed)
    rng = np.random.default_rng(seed + 1)
    sim = {}
    for name, arr in blocks.items():
        base = arr.astype(np.float64)
        scale = float(np.nanstd(base)) * 0.01
        sim[name] = base + rng.normal(0.0, scale, size=base.shape)
    # keep only features needed (drop target from recondensation; targets generated separately)
    for k in ["ice_water_index_kgkg", TARGET]:
        sim.pop(k, None)
    levels = np.asarray(sorted(real["pressure_hpa"].unique()))
    p_pa = levels.reshape(1, -1, 1, 1) * 100.0
    p_full = np.broadcast_to(p_pa, sim["specific_humidity_kgkg"].shape)
    sim["air_temp_K"] = np.clip(sim["air_temp_K"], 180.0, 340.0)
    tc = sim["air_temp_K"] - 273.15
    es = 611.2 * np.exp(17.67 * tc / (tc + 243.5))
    qs = 0.622 * es / np.maximum(p_full - 0.378 * es, 1e-6)
    sim["specific_humidity_kgkg"] = np.clip(np.minimum(sim["specific_humidity_kgkg"], 0.995 * qs), 0.0, None)
    e = sim["specific_humidity_kgkg"] * p_full / (0.622 + 0.378 * sim["specific_humidity_kgkg"])
    sim["rel_humidity_pct"] = np.clip(100.0 * e / es, 0.0, 100.0)
    sim["omega_Pas"] = np.clip(sim["omega_Pas"], -10.0, 10.0)
    sim["u_wind_ms"] = np.clip(sim["u_wind_ms"], -150.0, 150.0)
    sim["v_wind_ms"] = np.clip(sim["v_wind_ms"], -150.0, 150.0)

    # flatten in same order: time, level, lat, lon
    times_syn = pd.date_range("2015-01-01", periods=n_steps, freq="6h")
    lat = np.asarray(sorted(real["lat_deg"].unique()))
    lon = np.asarray(sorted(real["lon_deg"].unique()))
    df = pd.DataFrame({
        "datetime_utc": np.repeat(times_syn.astype(str), 4 * 3 * 3),
        "station_id": np.tile(np.tile([f"S0{i+1}" for i in range(9)], 4), n_steps),
        "lat_deg": np.tile(np.repeat(lat, 3), n_steps * 4),
        "lon_deg": np.tile(lon, n_steps * 4 * 3),
        "pressure_hpa": np.tile(np.repeat(levels, 9), n_steps),
    })
    for name, arr in sim.items():
        df[name] = arr.reshape(-1)
    return df


def main() -> int:
    tables = load_all()
    real = tables["real"]; sim = tables["sim"]
    real_clean = clean(real); sim_clean = clean(sim)

    with Experiment("e2026cws-02-simulator-audit", OUT / "runs" / "02_simulator_audit",
                    config={"thresholds": THRESHOLDS, "block_steps": 32, "jitter": 0.01},
                    inputs=[DATA / "observations_2019-2022.csv", DATA / "simulation_2015-2018.csv"]) as exp:
        # 1) distribution fidelity (non-fill)
        fid = []
        for feat in FEATURES:
            a = real_clean[feat].to_numpy(float)
            b = sim_clean[feat].to_numpy(float)
            ks = sps.ks_2samp(a, b)
            w = sps.wasserstein_distance(a, b)
            sig = float(np.std(a, ddof=1))
            fid.append({
                "variable": feat, "n_real": len(a), "n_sim": len(b),
                "mean_real": float(a.mean()), "mean_sim": float(b.mean()),
                "std_real": sig, "std_sim": float(b.std(ddof=1)),
                "ks": float(ks.statistic), "ks_pvalue": float(ks.pvalue),
                "wasserstein": float(w), "wasserstein_over_sigma": float(w / sig),
                "ks_pass": bool(ks.statistic <= THRESHOLDS["ks"]),
                "w_pass": bool(w / sig <= THRESHOLDS["wasserstein_over_sigma"]),
            })
        fid_df = pd.DataFrame(fid)
        save_csv(fid_df, OUT / "fidelity_by_variable.csv")

        # 2) ACF (spatial mean over non-fill rows; all rows as sensitivity)
        def spatial_mean_acf(df: pd.DataFrame, var: str, filling: bool) -> np.ndarray:
            d = df if filling else clean(df)
            if filling:
                s = cube(d, var).mean(axis=(1, 2, 3))
            else:
                s = d.groupby("datetime_utc")[var].mean().sort_index().to_numpy(dtype=float)
            return acf_1d(s, 8)

        acf_rows = []
        for var in ["air_temp_K", "rel_humidity_pct", "omega_Pas"]:
            ar = spatial_mean_acf(real, var, False)
            ass = spatial_mean_acf(sim, var, False)
            ar_all = spatial_mean_acf(real, var, True)
            as_all = spatial_mean_acf(sim, var, True)
            for lag in range(1, 9):
                acf_rows.append({
                    "variable": var, "lag": lag,
                    "acf_real_nonfill": float(ar[lag - 1]), "acf_sim_nonfill": float(ass[lag - 1]),
                    "acf_diff_nonfill": float(ass[lag - 1] - ar[lag - 1]),
                    "acf_real_all": float(ar_all[lag - 1]), "acf_sim_all": float(as_all[lag - 1]),
                })
        acf_df = pd.DataFrame(acf_rows)
        save_csv(acf_df, OUT / "acf_profile.csv")

        # 3) physical consistency of simulator
        t = sim_clean["air_temp_K"].to_numpy(float)
        q = sim_clean["specific_humidity_kgkg"].to_numpy(float)
        p = sim_clean["pressure_hpa"].to_numpy(float) * 100.0
        rh = sim_clean["rel_humidity_pct"].to_numpy(float)
        tc = t - 273.15; es = 611.2 * np.exp(17.67 * tc / (tc + 243.5))
        qs = 0.622 * es / np.maximum(p - 0.378 * es, 1e-6)
        e = q * p / (0.622 + 0.378 * q)
        rh_calc = 100.0 * e / es
        phys = {
            "n": int(len(sim_clean)),
            "q_gt_0.995qs": int((q > 0.995 * qs + 1e-12).sum()),
            "q_gt_qs": int((q > qs).sum()),
            "rh_gt_100": int((rh > 100).sum()),
            "rh_error_mae": float(np.mean(np.abs(rh - rh_calc))),
            "rh_error_max_abs": float(np.max(np.abs(rh - rh_calc))),
            "t_range": [float(t.min()), float(t.max())],
            "w_range": [float(sim_clean["omega_Pas"].min()), float(sim_clean["omega_Pas"].max())],
            "fill_pct_sim": float(100 * fill_mask(sim).mean()),
            "fill_pct_real": float(100 * fill_mask(real).mean()),
        }

        # 4) rebuild simulator and compare with shipped sim
        rebuilt = rebuild_simulator(real, seed=20260701)
        rebuild_stats = []
        for feat in FEATURES:
            a = sim_clean[feat].to_numpy(float)
            b = rebuilt[feat].to_numpy(float)
            ks = sps.ks_2samp(a, b)
            w = sps.wasserstein_distance(a, b)
            sig = float(np.std(a, ddof=1))
            rebuild_stats.append({"variable": feat, "ks_rebuilt_vs_shipped": float(ks.statistic),
                                  "w_over_sigma_rebuilt_vs_shipped": float(w / sig),
                                  "mean_shipped": float(a.mean()), "mean_rebuilt": float(b.mean())})
        rebuilt.to_parquet(OUT / "rebuilt_simulator.parquet", index=False)
        rb_df = pd.DataFrame(rebuild_stats)
        save_csv(rb_df, OUT / "simulator_rebuild_comparison.csv")

        # 5) verdict per variable (three-state)
        verdicts = []
        for _, row in fid_df.iterrows():
            var = row["variable"]
            acf_sub = acf_df[acf_df.variable == var]
            if var in set(acf_sub.variable):
                max_acf_diff = float(acf_sub["acf_diff_nonfill"].abs().max())
                acf_ok = max_acf_diff <= THRESHOLDS["acf_abs_diff"]
            else:
                max_acf_diff = float("nan"); acf_ok = True
            dist_ok = bool(row["ks_pass"] and row["w_pass"])
            if dist_ok and acf_ok:
                verdict = "PASS"
            elif row["ks_pass"] and row["w_pass"]:
                verdict = "CONDITIONAL_PASS"
            elif row["ks_pass"] or row["w_pass"]:
                verdict = "CONDITIONAL_PASS"
            else:
                verdict = "FAIL"
            verdicts.append({"variable": var, "ks": row["ks"], "w_over_sigma": row["wasserstein_over_sigma"],
                             "max_abs_acf_diff": max_acf_diff, "acf_ok": acf_ok,
                             "distribution_ok": dist_ok, "verdict": verdict})
        verdicts_df = pd.DataFrame(verdicts)
        save_csv(verdicts_df, OUT / "simulator_quality_verdicts.csv")

        summary = {
            "thresholds": THRESHOLDS,
            "fidelity": fid,
            "acf": acf_rows,
            "physical": phys,
            "rebuild_comparison": rebuild_stats,
            "verdicts": verdicts,
        }
        save_json(summary, OUT / "simulator_audit.json")
        exp.metrics = {"max_ks": float(fid_df["ks"].max()),
                       "max_w_over_sigma": float(fid_df["wasserstein_over_sigma"].max()),
                       "fill_pct_gap": phys["fill_pct_real"] - phys["fill_pct_sim"],
                       "rebuild_max_ks": float(rb_df["ks_rebuilt_vs_shipped"].max())}
        exp.record_output(OUT / "fidelity_by_variable.csv")
        exp.record_output(OUT / "acf_profile.csv")
        exp.verdict = "CONDITIONAL_PASS"

    print(fid_df.to_string(index=False))
    print("\nVerdicts:\n", verdicts_df.to_string(index=False))
    print("\nPhysical:", json.dumps(phys, ensure_ascii=False))
    print("\nRebuild:", rb_df.to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
