---
name: mcm-04-statistical-analysis
description: 数据审计与统计分析：描述统计、缺失/异常/填充值、相关性/共线性、假设检验、回归诊断、Bootstrap/置信区间，产出 data_audit.json 与 stats_report.md。
---

# MCM-04 Statistical Analysis

## 角色与边界
先审计数据，再做统计推断与诊断。不直接选复杂模型（交 MCM-11）；不做因果过度声称；不改原始数据。

## 输入
- 原始数据（CSV/Parquet/NetCDF 等）与数据字典
- `problem_spec.json`
- 采样/时间/空间结构信息

## 输出
- `data_audit.json` + `data_audit.md`：行列、缺失、异常、填充值判据、物理范围、时间/空间结构、泄漏风险
- `stats_report.md`：描述统计、相关性/共线性、假设检验、效应量、诊断、置信区间
- `stats_tables/`：CSV 表
- 必要时 `clean_data.parquet`（派生数据，附脚本）

## 工作流
1. **结构审计**：`mcm2.data.audit_dataframe`；检查列类型、唯一值、重复、常量列、范围。
2. **缺失与填充值**：区分真缺失/0 填充/物理极端；例如 `q=0 且 RH=0 而 T 正常` → 填充值（`detect_fill_values`）；给出判据与处理策略，并量化对结果的影响。
3. **物理/逻辑一致性**：用公式复算（如 `RH=100e/e_s`，`thermodynamic_consistency`）；报告不一致/过饱和比例。
4. **描述统计**：均值/中位数/IQR/偏度/峰度；分组统计。
5. **相关与共线性**：Pearson/Spearman 矩阵、VIF/条件数；指出结构性共线（如 RH 由 T,q,p 决定），不要与 T,q 同时当独立特征而不说明。
6. **检验**：根据问题选 t/Welch/ANOVA/Kruskal-Wallis/卡方/置换检验；报告效应量与 CI，不只报 p。
7. **回归诊断**：残差、异方差、自相关（Durbin-Watson）、正态性、异常点（`regression_diagnostics`）。
8. **重采样**：时间序列用块 bootstrap（`block_bootstrap_indices`），空间用留站/分组；明确独立性假设。
9. **泄漏检查**：训练/验证/测试是否按时间/空间/个体隔离；特征是否含目标派生信息。
10. **交接**：审计结果给 MCM-03/05/06/07/11。

## 质量门
- [ ] 审计覆盖每列（缺失/范围/唯一值）
- [ ] 填充值有判据与影响量化
- [ ] 共线性/结构性相依明确说明
- [ ] 检验有假设检查、效应量、CI
- [ ] 重采样单位正确（时间块/空间组）
- [ ] 无“随机切分时间序列”
- [ ] 未修改原始数据

## 协作
- 由 `data_analyst` 角色执行；MCM-03 用审计结果建模；MCM-07 独立复核
- 工具：`mcm2.data`、`mcm2.stats`；规范：实验/复现标准
