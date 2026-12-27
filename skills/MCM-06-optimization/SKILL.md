---
name: mcm-06-optimization
description: 优化建模与求解：LP/MILP/非线性/多目标/鲁棒/随机/动态规划/网络/资源分配，含敏感性、对偶与最优性说明。
---

# MCM-06 Optimization

## 角色与边界
把决策问题写成明确定义的优化模型并求解、验证、解释。不做无依据的启发式“最优”；不混用目标函数与约束；不承诺 NP-hard 的全局最优（除非证明/求解器给出界）。

## 输入
- `problem_spec.json` 中的决策变量/目标/约束
- 数据（成本、容量、需求、权重）与不确定性描述
- 模型候选（MCM-03）

## 输出
- `optimization/model.md`：变量、目标、约束、单位、变量域（连续/整数/0-1）
- `optimization/config.json`：求解器、容差、时限、随机种子
- `optimization/results.json`：状态、最优值、解、对偶/影子价格、最优性间隙
- `optimization/sensitivity.csv`：参数扰动/影子价格/情景
- `optimization/pareto.csv`（多目标）

## 建模步骤
1. **变量**：决策变量、辅助变量、指示变量；下标集合与含义。
2. **目标**：最小/最大化；多目标需声明权重或给 Pareto 前沿；目标单位/尺度。
3. **约束**：资源、逻辑、平衡、边界；线性化说明（大 M 需给界）。
4. **可解性/复杂度**：LP/MILP/NLP/组合；规模与求解时限；NP-hard 需给启发式和界。
5. **求解**：
   - LP/MILP：`mcm2.optimization.solve_lp/solve_milp`（HiGHS）
   - 分配：`assignment_problem`；背包：`knapsack_dp`；网络流：`network_min_cost_flow`
   - 多目标：`pareto_front` / `weighted_pareto_tradeoff`
   - 非凸/黑箱：`mcm2.algorithms`（GA/PSO/SA/BayesOpt）
6. **敏感性**：影子价格、参数 ±10%/±20%、权重扫描、情景分析；报告最优解稳定性。
7. **验证**：约束逐条核验、最优性间隙、与贪心/基线对比、不可行原因诊断。

## 质量门
- [ ] 变量域（连续/整数/0-1）明确
- [ ] 目标与约束单位一致；无漏约束
- [ ] 求解状态与最优性间隙记录；未证明最优不写“最优”
- [ ] 多目标给前沿或权重敏感性
- [ ] 至少一个敏感性/情景分析
- [ ] 结果可被代码重算

## 协作
- 上游：MCM-01/03/04；下游：MCM-07（验证）、MCM-11（方案比较）、MCM-09（图）
- 角色：`optimizer`；与 `modeler` 确认模型一致
- 规范：数学符号/实验标准
