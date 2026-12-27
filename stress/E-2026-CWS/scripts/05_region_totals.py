#!/usr/bin/env python3
"""E-2026-CWS Tasks (c)/(e-a): regional total, seasonality, weights, leave-one-out."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from common import (DATA, OUT, TARGET, clean, cube, fill_mask, layer_weights, load_all,
                    resource_total, save_csv, save_json)

from mcm2.core import Experiment

RHO_W = 1000.0


def annual_table(values: np.ndarray, times: pd.DatetimeIndex) -> pd.DataFrame:
    df = pd.DataFrame({"time": times, "W": values})
    df["year"] = df["time"].dt.year
    g = df.groupby("year")["W"].agg(["count", "sum", "mean"]).reset_index()
    g["sum_m3"] = g["sum"]
    return g


def nan_subset_total(df: pd.DataFrame, drop_cells=None, drop_levels=None) -> np.ndarray:
    """Area-weighted network estimator ignoring fill cells per time step."""
    w = layer_weights(df)
    qc = cube(df, TARGET)[:, :3].copy()
    valid = ~fill_mask(df).to_numpy().reshape(qc.shape[0], 4, 3, 3)[:, :3]
    mask = np.ones((3, 3, 3), dtype=bool)
    if drop_cells:
        for j, i in drop_cells:
            mask[:, j, i] = False
    if drop_levels:
        for k in drop_levels:
            if k < 3:
                mask[k] = False
    m = valid & mask[None, :, :, :]
    wm = w * m
    num = np.nansum(wm * np.where(m, qc, 0.0), axis=(1, 2, 3))
    den = wm.sum(axis=(1, 2, 3))
    full = w.sum(axis=(1, 2, 3))
    return (num / np.maximum(den, 1e-30) * full) / RHO_W


def main() -> int:
    tables = load_all()
    real = tables["real"]; hold = tables["hold"]
    times = pd.to_datetime(pd.unique(real["datetime_utc"]))
    times_h = pd.to_datetime(pd.unique(hold["datetime_utc"]))

    with Experiment("e2026cws-05-region-totals", OUT / "runs" / "05_region_totals",
                    config={"levels": [600, 500, 400, 300], "grid": "3x3", "rho_w": RHO_W},
                    inputs=[DATA / "observations_2019-2022.csv", DATA / "observations_2023.csv"]) as exp:
        W_real = resource_total(real)
        W_hold = resource_total(hold)

        ann = annual_table(W_real, times)
        ann_h = annual_table(W_hold, times_h)
        annual = {int(r["year"]): float(r["sum_m3"]) for _, r in ann.iterrows()}
        annual[2023] = float(ann_h["sum_m3"].iloc[0])
        train_mean = float(np.mean(list(annual.values())[:4]))
        interannual_spread = float((max(list(annual.values())[:4]) - min(list(annual.values())[:4])) / train_mean)

        # monthly climatology (mean per 6h step by month)
        mon = pd.DataFrame({"month": times.month, "W": W_real}).groupby("month")["W"].agg(["mean", "std", "min", "max"])
        peak_month = int(mon["mean"].idxmax()); dry_month = int(mon["mean"].idxmin())
        seasonal_amp = float(mon["mean"].max() / mon["mean"].min())
        season_map = {12: "DJF", 1: "DJF", 2: "DJF", 3: "MAM", 4: "MAM", 5: "MAM",
                      6: "JJA", 7: "JJA", 8: "JJA", 9: "SON", 10: "SON", 11: "SON"}
        mon_df = mon.reset_index()
        mon_df["season"] = mon_df["month"].map(season_map)

        # layer weights (long-term mean)
        w = layer_weights(real)
        wsum = w.sum(axis=0)  # (3,3,3)
        lvl_share = wsum.sum(axis=(1, 2)) / wsum.sum()
        cell_weight = wsum / wsum.sum()

        # LOO network using fill-aware estimator
        base = nan_subset_total(real).mean()
        loo_rows = []
        for j in range(3):
            for i in range(3):
                lat = float(real["lat_deg"].iloc[(j * 3 + i)])
                lon = float(real["lon_deg"].iloc[(j * 3 + i)])
                sub = nan_subset_total(real, drop_cells=[(j, i)]).mean()
                loo_rows.append({"removed_station": f"lat{lat:.1f}_lon{lon:.1f}",
                                 "remaining_mean_m3": float(sub), "relative_change": float(sub / base - 1)})
        loo_station = pd.DataFrame(loo_rows).sort_values("relative_change")
        lvl_rows = []
        for k in range(3):
            sub = nan_subset_total(real, drop_levels=[k]).mean()
            lvl_rows.append({"removed_level_hpa": float([600, 500, 400][k]),
                             "remaining_mean_m3": float(sub), "relative_change": float(sub / base - 1)})
        loo_level = pd.DataFrame(lvl_rows)

        result = {
            "annual_totals_m3": annual,
            "train_mean_annual_m3": train_mean,
            "holdout_2023_relative_to_train_mean": annual[2023] / train_mean - 1,
            "interannual_spread_2019_2022": interannual_spread,
            "seasonal_amplitude_ratio": seasonal_amp,
            "peak_month": peak_month, "dry_month": dry_month,
            "weight_share_by_layer": {"600": float(lvl_share[0]), "500": float(lvl_share[1]), "400": float(lvl_share[2])},
            "loo_station_range": [float(loo_station.relative_change.min()), float(loo_station.relative_change.max())],
            "loo_level": loo_level.to_dict(orient="records"),
            "note": "W(t) is per 6h in m3; annual sums use all steps (fill rows have qc=0 by construction).",
        }
        save_json(result, OUT / "region_totals.json")
        save_csv(ann, OUT / "annual_totals_real.csv")
        save_csv(mon_df, OUT / "monthly_climatology.csv")
        save_csv(loo_station, OUT / "loo_station.csv")
        save_csv(loo_level, OUT / "loo_level.csv")
        save_csv(pd.DataFrame({"pressure_hpa": [600, 500, 400], "weight_share": lvl_share}),
                 OUT / "weight_by_level.csv")
        save_csv(pd.DataFrame({"cell_index": np.arange(27),
                               "lat_deg": np.repeat([27.5, 30.0, 32.5], 9),
                               "lon_deg": np.tile([87.5, 90.0, 92.5], 9),
                               "weight_share": cell_weight.reshape(-1)}), OUT / "cell_weights.csv")

        exp.metrics = {"annual_2019": annual[2019], "annual_2023": annual[2023],
                       "seasonal_amplitude": seasonal_amp, "peak_month": peak_month,
                       "dry_month": dry_month, "interannual_spread": interannual_spread}
        exp.record_output(OUT / "region_totals.json")
        exp.verdict = "PASS"

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
