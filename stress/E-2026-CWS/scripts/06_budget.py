#!/usr/bin/env python3
"""E-2026-CWS Task (e): fixed-size mixing experiment and pricing rule measured on W."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from common import (DATA, OUT, TARGET, clean, cube, layer_weights, load_all,
                    resource_total, save_csv, save_json)

from mcm2.core import Experiment
from mcm2.models import fit_model, regression_metrics

Y_SCALE = 1e8
N_ARM = 40000
ALPHA = 0.5
PRICE_RATIO = 1.2
BUDGET = 50000


def total_metrics_for(df_full: pd.DataFrame, pred: np.ndarray) -> dict:
    w = layer_weights(df_full)
    W_true = resource_total(df_full, w)
    W_pred = (w * pred.reshape(-1, 4, 3, 3)[:, :3]).sum(axis=(1, 2, 3)) / 1000.0
    diff = W_pred - W_true
    pos = np.abs(W_true) > 1e-6 * np.mean(np.abs(W_true))
    return {
        "total_rmse_m3": float(np.sqrt(np.mean(diff ** 2))),
        "total_relative_rmse": float(np.sqrt(np.mean(diff ** 2)) / np.mean(W_true)),
        "total_relative_bias": float(np.sum(diff) / np.sum(W_true)),
        "total_mape_defined": float(np.mean(np.abs(diff[pos]) / np.abs(W_true[pos]))) if pos.any() else float("nan"),
        "mape_defined_share": float(pos.mean()),
        "r2_time_series": float(1 - np.sum(diff ** 2) / np.sum((W_true - W_true.mean()) ** 2)),
    }


def main() -> int:
    tables = load_all()
    real = clean(tables["real"]); sim = clean(tables["sim"])
    test_full = tables["real"][tables["real"]["year"] == 2021].copy()
    test_clean = clean(test_full)

    pool_real = real[real["year"] == 2019].reset_index(drop=True)
    pool_sim = sim[sim["year"].between(2015, 2018)].reset_index(drop=True)
    cols = ["air_temp_K", "specific_humidity_kgkg", "rel_humidity_pct", "u_wind_ms", "v_wind_ms", "omega_Pas", "pressure_hpa"]
    rng = np.random.default_rng(7)

    arms = [("E", 0.0), ("D", 0.25), ("C", 0.5), ("B", 0.75), ("A", 1.0)]
    rows = []
    with Experiment("e2026cws-06-budget-mixing", OUT / "runs" / "06_budget_mixing",
                    config={"n_arm": N_ARM, "arms": arms, "alpha": ALPHA, "price_ratio": PRICE_RATIO,
                            "budget": BUDGET, "model": "lightgbm", "metric": "total W (test year 2021)"},
                    inputs=[DATA / "observations_2019-2022.csv", DATA / "simulation_2015-2018.csv"]) as exp:
        for label, frac in arms:
            n_real = int(round(N_ARM * frac)); n_sim = N_ARM - n_real
            idx_real = rng.choice(len(pool_real), size=n_real, replace=False) if n_real else np.array([], dtype=int)
            idx_sim = rng.choice(len(pool_sim), size=n_sim, replace=False) if n_sim else np.array([], dtype=int)
            df_train = pd.concat([pool_real.iloc[idx_real], pool_sim.iloc[idx_sim]], ignore_index=True)
            res = fit_model("lightgbm", df_train[cols].to_numpy(float), df_train[TARGET].to_numpy(float) * Y_SCALE,
                            test_clean[cols].to_numpy(float), test_clean[TARGET].to_numpy(float) * Y_SCALE,
                            n_estimators=300, learning_rate=0.06, num_leaves=63, n_jobs=4)
            pred_full = res.estimator.predict(test_full[cols].to_numpy(float)) / Y_SCALE
            tm = total_metrics_for(test_full, pred_full)
            per_cell = regression_metrics(test_clean[TARGET].to_numpy(float),
                                          res.estimator.predict(test_clean[cols].to_numpy(float)) / Y_SCALE)
            rows.append({"arm": label, "real_fraction": frac, "n_real": n_real, "n_simulated": n_sim,
                         **tm, "per_cell_r2": per_cell["r2"], "per_cell_rmse": per_cell["rmse"]})
            print(f"arm {label} f={frac}: total_rmse={tm['total_rmse_m3']:.1f} rel_rmse={tm['total_relative_rmse']:.4f} R2cell={per_cell['r2']:.4f}", flush=True)

        df = pd.DataFrame(rows).sort_values("real_fraction")
        save_csv(df, OUT / "mix_arms.csv")
        R_sim = float(df.loc[df.arm == "E", "total_rmse_m3"].iloc[0])
        R_real = float(df.loc[df.arm == "A", "total_rmse_m3"].iloc[0])
        delta = float((R_sim - R_real) / R_sim)
        spread = float((df.total_rmse_m3.max() - df.total_rmse_m3.min()) / df.total_rmse_m3.mean())
        rho_star = float((R_sim / R_real) ** (1.0 / ALPHA))
        # matched-spend counts
        n_sim_budget = BUDGET / 1.0
        n_real_budget = BUDGET / PRICE_RATIO
        decision = ("buy simulation capacity; keep existing real observations for validation/calibration"
                    if PRICE_RATIO > rho_star else "buy more real observations")
        result = {
            "arms": rows,
            "R_sim_m3": R_sim, "R_real_m3": R_real,
            "delta": delta, "spread": spread,
            "delta_within_spread": bool(abs(delta) < spread),
            "rho_star": rho_star, "price_ratio": PRICE_RATIO, "alpha": ALPHA,
            "verdict": "no measurable source effect (delta < spread)" if abs(delta) < spread else "measurable effect",
            "budget_decision": {
                "rule": "buy real iff c_real/c_sim < rho_star",
                "given_price_ratio": PRICE_RATIO, "rho_star": rho_star,
                "budget": BUDGET, "sim_samples_at_budget": n_sim_budget,
                "real_samples_at_budget": n_real_budget, "recommendation": decision,
                "note": "Always retain real observations for validation, conformal calibration and total truth checks; do not spend the whole budget on simulation."
            },
        }
        save_json(result, OUT / "budget_decision.json")
        exp.metrics = {"R_sim": R_sim, "R_real": R_real, "delta": delta, "spread": spread,
                       "rho_star": rho_star, "decision": decision}
        exp.record_output(OUT / "mix_arms.csv")
        exp.verdict = "PASS" if abs(delta) < spread else "CONDITIONAL_PASS"

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
