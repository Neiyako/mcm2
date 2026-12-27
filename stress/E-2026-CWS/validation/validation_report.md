# E-2026-CWS 独立验证报告

选定模型：`mlp` / `state7`

## 1. 留出年（2023）逐点指标

- R² = 0.6883 (block bootstrap 95% CI 0.6674–0.7088)
- RMSE = 1.878e-08 (CI 1.678e-08–2.137e-08)
- 效率 η = R²/0.6783 = 1.0148 (CI 0.984–1.045)
- 负预测率 = 15.395%

## 2. 总量层误差传播

- 年总量真值 = 6.0367e+07 m³，预测 = 6.1011e+07 m³
- 年总量相对偏差 = 1.07%
- 逐时总量相对 RMSE（RMSE/均值）= 48.22%
- 逐时总量相关系数 = 0.894

## 3. 共形区间（2020 校准 → 2023 检验）

- 全局：覆盖率 0.883（名义 0.90），平均宽度 3.906e-08
- 分组（RH）：覆盖率 0.902，平均宽度 3.522e-08

## 4. 判定

- `efficiency_eta` → **PASS**：R2 / provided ceiling 0.6783
- `total_relative_rmse` → **CONDITIONAL_PASS**：per-step W error propagated from per-cell predictions
- `conformal_coverage_global` → **PASS**：nominal 0.90, width 3.906e-08
- `conformal_coverage_group` → **PASS**：Mondrian/group conditional by RH bins
- `negative_prediction_rate` → **CONDITIONAL_PASS**：physical non-negativity not enforced
- `thermodynamic_consistency` → **PASS**：audited in step 01
- `baseline_gain` → **PASS**：selected mlp / state7
- `spatial_validation` → **NOT_RUN**：3x3 grid is degenerate for spatial validation (as stated in problem); no variogram claimed
- `multi_year_holdout` → **NOT_RUN**：only 2023 is held out
- `conformal_domain_shift` → **CONDITIONAL_PASS**：group conformal partly mitigates; not a guarantee

## 5. 关键观察

- 逐点 R² 接近可达上界，但总量相对 RMSE 仍大：逐点误差在时间/空间上相关，积分不会平均掉。
- 负预测率为 15.4%，说明线性输出头不满足物理非负性；应在论文中量化 softplus 等约束的代价。
- 共形区间全局覆盖与名义水平的差距以及分组修正效果见 `conformal.csv`。