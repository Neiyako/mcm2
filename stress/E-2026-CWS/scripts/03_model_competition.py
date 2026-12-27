#!/usr/bin/env python3
"""E-2026-CWS Tasks (b)/(c): model competition with time-based splits."""
from __future__ import annotations

import json
import time

import numpy as np
import pandas as pd

from common import (DATA, OUT, FEATURES, FEATURES_PLUS_P, TARGET,
                    ceiling_r2, clean, load_all, save_csv, save_json)

from mcm2.core import Experiment
from mcm2.models import fit_model, regression_metrics

SPLITS = {"train_real_year": 2019, "val_year": 2020, "test_year": 2021, "holdout_year": 2023}
Y_SCALE = 1e8  # target magnitude ~1e-8; scale for numeric stability of linear/MLP/XGB


def feature_sets() -> dict[str, list[str]]:
    return {
        "state6": FEATURES,
        "thermo6": ["air_temp_K", "specific_humidity_kgkg", "u_wind_ms", "v_wind_ms", "omega_Pas", "pressure_hpa"],
        "state7": FEATURES_PLUS_P,
    }


def eval_predictions(res, yva, yte, yho, Xva, Xte, Xho):
    pv = res.estimator.predict(Xva) / Y_SCALE
    pt = res.estimator.predict(Xte) / Y_SCALE
    ph = res.estimator.predict(Xho) / Y_SCALE
    return regression_metrics(yva, pv), regression_metrics(yte, pt), regression_metrics(yho, ph)


def main() -> int:
    tables = load_all()
    real = clean(tables["real"]); hold = clean(tables["hold"]); sim = clean(tables["sim"])
    train_real = real[real["year"] == SPLITS["train_real_year"]]
    val = real[real["year"] == SPLITS["val_year"]]
    test = real[real["year"] == SPLITS["test_year"]]
    train = pd.concat([sim[sim["year"].between(2015, 2018)], train_real], ignore_index=True)

    ceilings = {
        "provided_clwc_holdout": 0.6782841397393979,
        "provided_ciwc_holdout": 0.6649275287990755,
        "computed_clean_strict": ceiling_r2(hold, calibrated=False),
        "computed_clean_calibrated": ceiling_r2(hold, calibrated=True),
        "computed_all_strict": ceiling_r2(tables["hold"], calibrated=False),
        "computed_all_calibrated": ceiling_r2(tables["hold"], calibrated=True),
        "sigma": 0.55,
        "note": "strict uses mu=kappa*C*q_s; calibrated uses mu*exp(-sigma^2/2), matching the provided constant convention.",
    }
    save_json(ceilings, OUT / "ceiling.json")

    rows = []
    preds = {}
    fsets = feature_sets()
    plan = {
        "state6": ["mean", "ols", "ridge", "lasso", "lightgbm"],
        "thermo6": ["mean", "ols", "ridge", "lasso", "lightgbm"],
        "state7": ["mean", "ols", "ridge", "lasso", "lightgbm", "mlp", "xgboost", "random_forest"],
    }
    params = {
        "ridge": {"alpha": 1.0}, "lasso": {"alpha": 1e-4},
        "lightgbm": {"n_estimators": 300, "learning_rate": 0.06, "num_leaves": 63, "n_jobs": 4},
        "mlp": {"hidden_layer_sizes": (64, 32), "max_iter": 30, "batch_size": 2048,
                "learning_rate_init": 1e-3, "early_stopping": True},
        "xgboost": {"n_estimators": 300, "learning_rate": 0.06, "max_depth": 6, "n_jobs": 4},
        "random_forest": {"n_estimators": 200, "n_jobs": 4},
    }

    with Experiment("e2026cws-03-model-competition", OUT / "runs" / "03_model_competition",
                    config={"splits": SPLITS, "plan": plan, "train_rows": len(train), "y_scale": Y_SCALE},
                    inputs=[DATA / "observations_2019-2022.csv", DATA / "observations_2023.csv",
                            DATA / "simulation_2015-2018.csv"]) as exp:
        for fs_name, mnames in plan.items():
            cols = fsets[fs_name]
            Xtr = train[cols].to_numpy(float); ytr = train[TARGET].to_numpy(float)
            Xva = val[cols].to_numpy(float); yva = val[TARGET].to_numpy(float)
            Xte = test[cols].to_numpy(float); yte = test[TARGET].to_numpy(float)
            Xho = hold[cols].to_numpy(float); yho = hold[TARGET].to_numpy(float)
            for mname in mnames:
                try:
                    t0 = time.perf_counter()
                    kw = dict(params.get(mname, {}))
                    res = fit_model(mname, Xtr, ytr * Y_SCALE, Xva, yva * Y_SCALE, Xte, yte * Y_SCALE, **kw)
                    mva, mte, mho = eval_predictions(res, yva, yte, yho, Xva, Xte, Xho)
                    rows.append({
                        "feature_set": fs_name, "model": mname,
                        "n_val": len(yva), "n_test": len(yte), "n_holdout": len(yho),
                        **{f"val_{k}": v for k, v in mva.items() if k in {"r2", "rmse", "mae", "bias"}},
                        **{f"test_{k}": v for k, v in mte.items() if k in {"r2", "rmse", "mae", "bias"}},
                        **{f"holdout_{k}": v for k, v in mho.items() if k in {"r2", "rmse", "mae", "bias", "pearson_r", "negative_rate"}},
                        "fit_seconds": res.fit_seconds, "elapsed_seconds": round(time.perf_counter() - t0, 2),
                        "complexity_level": res.complexity_level,
                    })
                    if mname == "lightgbm" and fs_name == "state7":
                        preds["lightgbm_state7"] = res.estimator.predict(Xho) / Y_SCALE
                        fi = getattr(res.estimator, "feature_importances_", None)
                        if fi is not None:
                            fi = np.asarray(fi, float); fi = fi / max(fi.sum(), 1e-12)
                            save_csv(pd.DataFrame({"feature": cols, "importance": fi}).sort_values("importance", ascending=False),
                                     OUT / "feature_importance_lightgbm.csv")
                    if mname == "mlp" and fs_name == "state7":
                        preds["mlp_state7"] = res.estimator.predict(Xho) / Y_SCALE
                    if mname == "xgboost" and fs_name == "state7":
                        preds["xgboost_state7"] = res.estimator.predict(Xho) / Y_SCALE
                    print(f"[{fs_name}] {mname}: val_r2={mva['r2']:.4f} hold_r2={mho['r2']:.4f} hold_rmse={mho['rmse']:.3e} fit={res.fit_seconds:.1f}s", flush=True)
                except Exception as exc:
                    rows.append({"feature_set": fs_name, "model": mname, "error": f"{type(exc).__name__}: {exc}"})
                    print(f"[{fs_name}] {mname} ERROR {exc}", flush=True)

        comp = pd.DataFrame(rows)
        comp["holdout_efficiency_vs_provided"] = comp["holdout_r2"] / ceilings["provided_clwc_holdout"]
        save_csv(comp, OUT / "model_competition.csv")

        valid = comp[comp["val_rmse"].notna()].copy()
        best = valid.sort_values(["val_rmse", "complexity_level"]).iloc[0].to_dict()
        save_json({"selection_rule": "lowest validation RMSE (year 2020), ties -> lower complexity",
                   "best": best, "ceilings": ceilings}, OUT / "best_model.json")

        best_name = best["model"]; best_fs = best["feature_set"]; cols = fsets[best_fs]
        key = f"{best_name}_{best_fs}"
        if key in preds:
            yp = preds[key]
        else:
            res = fit_model(best_name, train[cols].to_numpy(float), train[TARGET].to_numpy(float) * Y_SCALE,
                            val[cols].to_numpy(float), val[TARGET].to_numpy(float) * Y_SCALE,
                            test[cols].to_numpy(float), test[TARGET].to_numpy(float) * Y_SCALE,
                            **params.get(best_name, {}))
            yp = res.estimator.predict(hold[cols].to_numpy(float)) / Y_SCALE
        hold_out = hold.copy(); hold_out["y_pred"] = yp
        hold_out.to_parquet(OUT / "holdout_predictions.parquet", index=False)
        if "lightgbm_state7" in preds:
            lg = hold.copy(); lg["y_pred"] = preds["lightgbm_state7"]
            lg.to_parquet(OUT / "holdout_predictions_lightgbm_state7.parquet", index=False)

        exp.metrics = {"best_model": best_name, "best_feature_set": best_fs,
                       "best_holdout_r2": float(best["holdout_r2"]),
                       "best_holdout_rmse": float(best["holdout_rmse"]),
                       "ceiling_provided": ceilings["provided_clwc_holdout"],
                       "efficiency": float(best["holdout_r2"] / ceilings["provided_clwc_holdout"])}
        exp.record_output(OUT / "model_competition.csv")
        exp.verdict = "PASS"

    print(comp.sort_values("val_rmse").to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
