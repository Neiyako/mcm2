#!/usr/bin/env python3
"""Build the single-source number ledger and LaTeX macros for the E-2026-CWS paper."""
from __future__ import annotations

import json

import pandas as pd

from common import OUT, PAPER, RH_LABELS, VAL, save_json

from mcm2.report import NumberLedger


def j(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    audit = j(OUT / "data_audit.json")
    fid = pd.read_csv(OUT / "fidelity_by_variable.csv").set_index("variable")
    acf = pd.read_csv(OUT / "acf_profile.csv")
    sim = j(OUT / "simulator_audit.json")
    ceil = j(OUT / "ceiling.json")
    comp = pd.read_csv(OUT / "model_competition.csv")
    best = j(OUT / "best_model.json")["best"]
    boot = j(OUT / "bootstrap_ci.json")
    val = j(VAL / "verdicts.json")
    total = j(VAL / "total_error.json")
    conf = pd.read_csv(VAL / "conformal.csv")
    resid = pd.read_csv(VAL / "residual_by_rh.csv")
    abl = pd.read_csv(VAL / "ablation.csv")
    block = pd.read_csv(VAL / "sensitivity_block_size.csv")
    region = j(OUT / "region_totals.json")
    budget = j(OUT / "budget_decision.json")
    mix = pd.read_csv(OUT / "mix_arms.csv").set_index("arm")
    nonneg = j(OUT / "nonneg_constraint.json")["results"]
    loo = pd.read_csv(OUT / "loo_station.csv")
    loolev = pd.read_csv(OUT / "loo_level.csv").set_index("removed_level_hpa")

    L = NumberLedger()
    def add(k, v, **kw):
        L.add(k, float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v, **kw)

    # audit
    add("auditRealRows", audit["tables"]["real"]["rows"], source="outputs/data_audit.json", digits=0)
    add("auditHoldRows", audit["tables"]["hold"]["rows"], source="outputs/data_audit.json", digits=0)
    add("auditSimRows", audit["tables"]["sim"]["rows"], source="outputs/data_audit.json", digits=0)
    add("fillRealPct", audit["tables"]["real"]["fill_pct"], source="outputs/data_audit.json", digits=2)
    add("fillHoldPct", audit["tables"]["hold"]["fill_pct"], source="outputs/data_audit.json", digits=2)
    add("fillSimPct", audit["tables"]["sim"]["fill_pct"], source="outputs/data_audit.json", digits=2)
    add("qcZeroRealPct", audit["tables"]["real"]["qc_zero_pct"], source="outputs/data_audit.json", digits=2)
    add("rhGtHundredPct", audit["tables"]["real"]["rh_gt_100_pct"], source="outputs/data_audit.json", digits=2)
    add("thermoMae", audit["thermodynamics"]["real"]["rh_error_mae"], source="outputs/data_audit.json", digits=5)
    add("supersatReal", audit["thermodynamics"]["real"]["supersaturated"], source="outputs/data_audit.json", digits=0)
    add("fillSOneCount", audit["tables"]["real"]["fill_by_station"].get("S01", 0), source="outputs/data_audit.json", digits=0)
    add("fillSFourCount", audit["tables"]["real"]["fill_by_station"].get("S04", 0), source="outputs/data_audit.json", digits=0)

    # simulator
    for var, key in [("air_temp_K", "T"), ("specific_humidity_kgkg", "Q"), ("rel_humidity_pct", "Rh"),
                     ("u_wind_ms", "U"), ("v_wind_ms", "V"), ("omega_Pas", "W")]:
        add(f"ks{key}", fid.loc[var, "ks"], source="outputs/fidelity_by_variable.csv", digits=4)
        add(f"w{key}", fid.loc[var, "wasserstein_over_sigma"], source="outputs/fidelity_by_variable.csv", digits=4)
    for var, key in [("air_temp_K", "T"), ("rel_humidity_pct", "Rh"), ("omega_Pas", "W")]:
        r = acf[(acf.variable == var) & (acf.lag == 8)].iloc[0]
        add(f"acf{key}RealEight", r.acf_real_nonfill, source="outputs/acf_profile.csv", digits=3)
        add(f"acf{key}SimEight", r.acf_sim_nonfill, source="outputs/acf_profile.csv", digits=3)
    add("rebuildKt", pd.read_csv(OUT / "simulator_rebuild_comparison.csv").set_index("variable").loc["air_temp_K", "ks_rebuilt_vs_shipped"], source="outputs/simulator_rebuild_comparison.csv", digits=4)

    # ceilings & model
    add("ceilingProvided", ceil["provided_clwc_holdout"], source="outputs/ceiling.json", digits=4)
    add("ceilingStrict", ceil["computed_clean_strict"], source="outputs/ceiling.json", digits=4)
    add("ceilingCalibrated", ceil["computed_all_calibrated"], source="outputs/ceiling.json", digits=4)
    add("holdRsq", best["holdout_r2"], source="outputs/model_competition.csv", digits=4)
    add("holdRmse", best["holdout_rmse"], source="outputs/model_competition.csv", digits=3, sci=True)
    add("holdMae", best["holdout_mae"], source="outputs/model_competition.csv", digits=3, sci=True)
    add("holdBias", best["holdout_bias"], source="outputs/model_competition.csv", digits=3, sci=True)
    add("holdPearson", best["holdout_pearson_r"], source="outputs/model_competition.csv", digits=3)
    add("holdNegPct", best["holdout_negative_rate"] * 100, source="outputs/model_competition.csv", digits=2)
    add("valRsq", best["val_r2"], source="outputs/model_competition.csv", digits=4)
    add("effEta", boot["efficiency"]["estimate"], source="outputs/bootstrap_ci.json", digits=4)
    add("etaLow", boot["efficiency"]["ci_low"], source="outputs/bootstrap_ci.json", digits=4)
    add("etaHigh", boot["efficiency"]["ci_high"], source="outputs/bootstrap_ci.json", digits=4)
    add("rsqCiLow", boot["r2"]["ci_low"], source="outputs/bootstrap_ci.json", digits=4)
    add("rsqCiHigh", boot["r2"]["ci_high"], source="outputs/bootstrap_ci.json", digits=4)
    add("strictEta", best["holdout_r2"] / ceil["computed_clean_strict"], source="derived", digits=4)
    def comp_row(fs, model):
        return comp[(comp.feature_set == fs) & (comp.model == model)].iloc[0]
    add("xgbHoldRsq", comp_row("state7", "xgboost")["holdout_r2"], source="outputs/model_competition.csv", digits=4)
    add("lgbmHoldRsq", comp_row("state6", "lightgbm")["holdout_r2"], source="outputs/model_competition.csv", digits=4)
    add("rfHoldRsq", comp_row("state7", "random_forest")["holdout_r2"], source="outputs/model_competition.csv", digits=4)
    add("olsHoldRsq", comp_row("state7", "ols")["holdout_r2"], source="outputs/model_competition.csv", digits=4)
    add("xgbNegPct", comp_row("state7", "xgboost")["holdout_negative_rate"] * 100, source="outputs/model_competition.csv", digits=2)
    add("mlpFitSeconds", comp_row("state7", "mlp")["fit_seconds"], source="outputs/model_competition.csv", digits=1)

    # validation
    add("annualTrue", total["annual_true_m3"], source="validation/total_error.json", digits=4, sci=True)
    add("annualPred", total["annual_pred_m3"], source="validation/total_error.json", digits=4, sci=True)
    add("annualBiasPct", total["annual_relative_bias"] * 100, source="validation/total_error.json", digits=2)
    add("totalRelRmsePct", total["relative_rmse_to_mean"] * 100, source="validation/total_error.json", digits=2)
    add("totalCorr", total["pearson_r_time"], source="validation/total_error.json", digits=3)
    add("monthlyBiasStdPct", total["monthly_relative_bias_std"] * 100, source="validation/total_error.json", digits=2)
    cg = conf[conf.scheme == "global"].iloc[0]; cgrp = conf[conf.scheme == "group:pools_all"].iloc[0]
    add("conformalCoverage", cg.empirical_coverage, source="validation/conformal.csv", digits=3)
    add("conformalWidth", cg.mean_width, source="validation/conformal.csv", digits=3, sci=True)
    add("groupCoverage", cgrp.empirical_coverage, source="validation/conformal.csv", digits=3)
    add("groupWidth", cgrp.mean_width, source="validation/conformal.csv", digits=3, sci=True)
    add("maxResidMae", resid.mae.max(), source="validation/residual_by_rh.csv", digits=3, sci=True)
    add("maxResidMaeStrat", resid.loc[resid.mae.idxmax(), "stratum"], source="validation/residual_by_rh.csv")
    add("lowRhMae", resid.iloc[0].mae, source="validation/residual_by_rh.csv", digits=3, sci=True)
    add("ablThermoRmseDelta", abl.set_index("dropped_group").loc["thermodynamics", "rmse_delta"], source="validation/ablation.csv", digits=3, sci=True)
    add("ablThermoRsqDelta", abl.set_index("dropped_group").loc["thermodynamics", "r2_delta"], source="validation/ablation.csv", digits=3)
    add("ablDynRmseDelta", abl.set_index("dropped_group").loc["dynamics", "rmse_delta"], source="validation/ablation.csv", digits=3, sci=True)
    add("blockSeLow", block.r2_se.min(), source="validation/sensitivity_block_size.csv", digits=4)
    add("blockSeHigh", block.r2_se.max(), source="validation/sensitivity_block_size.csv", digits=4)

    # nonneg experiment
    lin = [r for r in nonneg if not r["nonneg_head"]][0]["holdout"]
    soft = [r for r in nonneg if r["nonneg_head"]][0]["holdout"]
    add("linearHeadRsq", lin["r2"], source="outputs/nonneg_constraint.json", digits=4)
    add("linearHeadNegPct", lin["negative_rate"] * 100, source="outputs/nonneg_constraint.json", digits=2)
    add("softplusRsq", soft["r2"], source="outputs/nonneg_constraint.json", digits=4)
    add("softplusNegPct", soft["negative_rate"] * 100, source="outputs/nonneg_constraint.json", digits=2)

    # region
    for year, key in [(2019, "Nineteen"), (2020, "Twenty"), (2021, "TwentyOne"), (2022, "TwentyTwo"), (2023, "TwentyThree")]:
        add(f"annual{key}", region["annual_totals_m3"][str(year)], source="outputs/region_totals.json", digits=4, sci=True)
    add("trainMeanAnnual", region["train_mean_annual_m3"], source="outputs/region_totals.json", digits=4, sci=True)
    add("holdVsTrainPct", region["holdout_2023_relative_to_train_mean"] * 100, source="outputs/region_totals.json", digits=2)
    add("interannualSpreadPct", region["interannual_spread_2019_2022"] * 100, source="outputs/region_totals.json", digits=2)
    add("seasonalAmp", region["seasonal_amplitude_ratio"], source="outputs/region_totals.json", digits=2)
    add("peakMonth", region["peak_month"], source="outputs/region_totals.json", digits=0)
    add("dryMonth", region["dry_month"], source="outputs/region_totals.json", digits=0)
    add("weightSixHundredPct", region["weight_share_by_layer"]["600"] * 100, source="outputs/region_totals.json", digits=2)
    add("weightFiveHundredPct", region["weight_share_by_layer"]["500"] * 100, source="outputs/region_totals.json", digits=2)
    add("weightFourHundredPct", region["weight_share_by_layer"]["400"] * 100, source="outputs/region_totals.json", digits=2)
    add("looMinPct", loo.relative_change.min() * 100, source="outputs/loo_station.csv", digits=2)
    add("looMaxPct", loo.relative_change.max() * 100, source="outputs/loo_station.csv", digits=2)
    add("looLevelSixPct", loolev.loc[600.0, "relative_change"] * 100, source="outputs/loo_level.csv", digits=2)
    add("looLevelFivePct", loolev.loc[500.0, "relative_change"] * 100, source="outputs/loo_level.csv", digits=2)
    add("looLevelFourPct", loolev.loc[400.0, "relative_change"] * 100, source="outputs/loo_level.csv", digits=2)

    # budget
    add("rSim", budget["R_sim_m3"], source="outputs/budget_decision.json", digits=1)
    add("rReal", budget["R_real_m3"], source="outputs/budget_decision.json", digits=1)
    add("deltaMix", budget["delta"], source="outputs/budget_decision.json", digits=4)
    add("spreadMix", budget["spread"], source="outputs/budget_decision.json", digits=4)
    add("rhoStar", budget["rho_star"], source="outputs/budget_decision.json", digits=3)
    add("priceRatio", budget["price_ratio"], source="outputs/budget_decision.json", digits=2)
    add("budgetTotal", budget["budget_decision"]["budget"], source="outputs/budget_decision.json", digits=0)
    add("simSamples", budget["budget_decision"]["sim_samples_at_budget"], source="outputs/budget_decision.json", digits=0)
    add("realSamples", budget["budget_decision"]["real_samples_at_budget"], source="outputs/budget_decision.json", digits=0)
    for arm in ["E", "D", "C", "B", "A"]:
        add(f"arm{arm}Rmse", mix.loc[arm, "total_rmse_m3"], source="outputs/mix_arms.csv", digits=1)
        add(f"arm{arm}Rsq", mix.loc[arm, "per_cell_r2"], source="outputs/mix_arms.csv", digits=4)

    # reference comparison (from archived answer key)
    add("refHoldRsq", 0.68325399844978, source="archived reference/resource_summary.json", digits=4)
    add("refDelta", 0.013810163981729122, source="archived reference/resource_summary.json", digits=4)
    add("refSpread", 0.016307424132866306, source="archived reference/resource_summary.json", digits=4)
    add("refRhoStar", 1.028203210318868, source="archived reference/resource_summary.json", digits=3)

    PAPER.mkdir(parents=True, exist_ok=True)
    L.save_json(PAPER / "numbers.json")
    L.save_tex(PAPER / "numbers.tex")
    print(f"wrote {len(L.values)} numbers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
