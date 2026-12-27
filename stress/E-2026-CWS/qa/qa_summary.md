# E-2026-CWS QA Report — PASS

- paper: `paper/main.pdf` sha256 `30e46e849a05726b8e86105a73a97b688908a4e98fa728837550265b79ab6be0`
- tex audit: CONDITIONAL_PASS (citations=13, macros=117)
- verdict counts: {'PASS': 5, 'CONDITIONAL_PASS': 3, 'NOT_RUN': 2}

## Findings

- [pass] exists:data_audit: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/outputs/data_audit.json
- [pass] exists:fidelity: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/outputs/fidelity_by_variable.csv
- [pass] exists:simulator_audit: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/outputs/simulator_audit.json
- [pass] exists:model_competition: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/outputs/model_competition.csv
- [pass] exists:bootstrap_ci: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/outputs/bootstrap_ci.json
- [pass] exists:region_totals: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/outputs/region_totals.json
- [pass] exists:budget_decision: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/outputs/budget_decision.json
- [pass] exists:mix_arms: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/outputs/mix_arms.csv
- [pass] exists:nonneg: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/outputs/nonneg_constraint.json
- [pass] exists:verdicts: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/validation/verdicts.json
- [pass] exists:total_error: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/validation/total_error.json
- [pass] exists:conformal: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/validation/conformal.csv
- [pass] exists:paper_tex: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/paper/main.tex
- [pass] exists:paper_pdf: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/paper/main.pdf
- [pass] exists:paper_bib: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/paper/references.bib
- [pass] exists:paper_numbers: /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS/paper/numbers.tex
- [pass] tex_audit_status: CONDITIONAL_PASS
- [pass] holdout_r2_matches: 0.6883032480169942 vs 0.6883032480169942
- [pass] delta_matches: 0.0026984391507572634 vs 0.0026984391507572634
- [pass] total_rmse_matches: 48.220483582270276 vs 48.220483582270276
- [pass] rho_star_matches: 1.0054188018845691 vs 1.0054188018845691
- [pass] validation_verdicts: {"PASS": 5, "CONDITIONAL_PASS": 3, "NOT_RUN": 2}
- [pass] figures_exist: 14 figures, missing=[]
