---
name: mcm-05-machine-learning
description: 机器学习建模与模型竞争：线性/树/集成/GP/MLP/时空/物理约束；先基线与简单模型，按数据与可解释性选择，禁止默认深度学习。
---

# MCM-05 Machine Learning

## 角色与边界
在 MCM-03 的候选与 MCM-04 的数据审计基础上，实现**候选模型组**并用统一协议比较。不预设 XGBoost/深度学习最好；不直接用测试集调参；不替代 MCM-07 的独立验证。

## 输入
- `model_candidates.md` / `model_spec.json`
- 清理后的训练/验证数据与切分协议（`data_audit.md`、`split.json`）
- 计算预算（本机 4 核/13 GB，无 GPU）

## 输出
- `ml/models_manifest.json`：每个模型的 family、特征、超参、种子、训练耗时
- `ml/metrics.csv`：模型 × 指标（验证集），含 CI
- `ml/learning_curve.csv`、`ml/feature_importance.csv`（或 SHAP，若装了）
- `ml/selection_report.md`：推荐模型与理由（交 MCM-11）

## 模型梯队（先低后高）
- L0 基线：训练均值 / 线性回归
- L1 可解释：Ridge/Lasso/Elastic Net、GAM、简单树/决策树
- L2 经典 ML：Random Forest、Gradient Boosting、SVR、Gaussian Process
- L3 深度：MLP、序列模型（仅样本量/结构支持时）
- L4 混合/约束：物理约束输出头、集成/堆叠

## 模型选择规则（必须遵守）
1. **先基线**：所有候选必须与均值/线性基线对比；没有超过基线就报告没有。
2. **数据特征匹配**：样本量小/高维→正则化线性/GP/RF；大样本非线性→GBDT；时空→滞后特征/时空 CV；物理约束→约束模型。
3. **解释性/计算成本**：同等精度优先更简单模型；本机 CPU 不跑大网络。
4. **可复现性**：固定种子、记录库版本；至少 3 个种子看稳定性（若耗时允许）。
5. **禁止默认**：不得因“流行”默认深度学习或 XGBoost；写清选择依据与放弃理由。
6. **防泄漏**：特征工程在训练集内拟合（标准化/编码在 Pipeline 中）；时间序列按时间切分。

## 工作流
1. 用 `mcm2.models.fit_model` 跑基线 + 2–4 候选（`mean/ols/ridge/lasso/random_forest/lightgbm/xgboost/mlp`）。
2. 验证集评估：`mcm2.models.regression_metrics`；若目标有可达上界，计算 `efficiency(r2, ceiling)`。
3. 学习曲线/样本量敏感性（如 25%/50%/75%/100% 训练集）。
4. 特征重要性/消融（`mcm2.validation.ablation_study`）或 SHAP（若 `shap` 已安装；未装则记录缺包）。
5. 残差/校准/误差分层（交 MCM-07）。
6. 输出推荐模型与备选，不锁定最终选择（MCM-11 汇总）。

## 质量门
- [ ] 有 L0 基线且报告了差值
- [ ] 至少 2 个模型族对比（如线性 + 树/MLP）
- [ ] 切分无泄漏；标准化只在训练集拟合
- [ ] 报告 R²/RMSE/MAE/偏差 + 置信区间/散布
- [ ] 有学习曲线或样本量敏感性（至少一个）
- [ ] 记录了计算成本与随机种子
- [ ] 未用测试集调参

## 协作
- 上游：MCM-03/04；下游：MCM-07（验证）、MCM-11（选择）、MCM-08（工程）
- 角色：`modeler` + `algorithm_engineer`
- 规范：实验/复现标准；若“物理约束”仅为软约束，必须量化代价
