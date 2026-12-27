---
name: mcm-07-model-validation
description: 模型可信性验证：时间/空间外推、交叉验证、独立数据、残差、敏感性、消融、不确定性量化、鲁棒性；给出带阈值的 PASS/FAIL 结论。
---

# MCM-07 Model Validation

## 角色与边界
**独立**验证模型与结论。不得直接照搬建模/算法 Agent 的自述；必须自己重算关键指标或从原始预测重算。禁止只用 R² 或单一指标证明模型优秀；禁止用测试集反调参。

## 输入
- 独立验证/测试数据（未参与训练/调参）
- 模型预测、`ml/metrics.csv`、`validation` 配置
- 模型定义（MCM-03）与声明（MCM-09/10）

## 输出
- `validation/validation_report.md`：每条验证：验证什么/数据/指标/阈值/结论/失败解释
- `validation/verdicts.json`：`{"check":"...","metric":...,"threshold":...,"verdict":"PASS|CONDITIONAL_PASS|FAIL|NOT_RUN","detail":...}`
- `validation/bootstrap.csv`、`conformal.csv`、`residual_strata.csv`、`ablation.csv`、`sensitivity.csv`

## 必做验证（按题目取用，至少 4 条相互独立）
1. **时间外推**：训练截至 T，测试未来年份/时段（按时间切分）。
2. **空间/分组外推**：留一站/一层/一区域/一组（GroupKFold）。
3. **独立数据/外部验证**：不同来源/年份/站点。
4. **残差与假设检验**：残差分布、异方差、自相关；`mcm2.stats.regression_diagnostics`。
5. **误差分层**：按关键协变量（如 RH、气压层、时段）报告 MAE/RMSE/n；`mcm2.validation.residual_stratification`。
6. **不确定性**：block bootstrap CI（时间块）、共形区间（独立校准集）、覆盖率/宽度；`mcm2.validation.conformal_report`、`group_conformal_quantiles`。
7. **敏感性**：关键参数/假设/特征 OAT 或网格；`one_at_a_time_sensitivity`。
8. **消融**：去掉特征组/模块后看指标变化；`ablation_study`。
9. **鲁棒性**：不同随机种子、模型族、样本量、数据扰动。
10. **基线对照**：均值/线性/简单模型；复杂模型必须证明增量价值。
11. **物理一致性**（如适用）：非负、单调、守恒、量纲；统计违反率。
12. **总量/聚合层验证**：逐点准 ≠ 聚合准；把误差按权重传播到总量并报告（如适用）。

## 判定规则
- 先写阈值再算；三态：`PASS` 达标；`CONDITIONAL_PASS` 有量化限制；`FAIL` 不达标；`NOT_RUN` 未执行（≠通过）。
- 统计显著 ≠ 实际重要；报告效应量与 CI。
- 若结果失败，**保留失败并解释**（如模型、数据、验证器本身）；不得洗成 PASS。
- 独立验证 Agent 复核：重算至少 3 个关键数字；若与主结果不一致，记录差异并调查。

## 质量门
- [ ] 至少 4 条独立验证（含 1 条外推 + 1 条不确定性 + 1 条基线）
- [ ] 每条有阈值、结论、证据路径
- [ ] 未用测试集调参
- [ ] 置信区间按正确重采样单位
- [ ] 失败/未运行如实记录
- [ ] 关键数字独立重算

## 协作
- 上游：MCM-05/06/08；下游：MCM-10/12；角色：`validator`（独立于 `modeler`）
- 工具：`mcm2.validation`、`mcm2.stats`、`mcm2.models`
