---
name: mcm-03-mathematical-modeling
description: 从问题出发提出候选数学模型：假设、变量、方程、可识别性/可解性、方案对比与选择依据，产出 model_candidates.md/model_spec.json。
---

# MCM-03 Mathematical Modeling

## 角色与边界
提出**多个候选模型**及其假设/公式/参数/求解路径，供 MCM-11 用数据竞争选择。禁止为用复杂算法而硬造模型；不直接实现代码（交 MCM-08），不写论文（MCM-10）。

## 输入
- `problem_spec.json`（MCM-01）、`data_audit.json`（MCM-04 数据审计）
- `literature_review.md`（MCM-02）
- 模型知识库：`knowledge/mcm_knowledge.db`（用 `python3 knowledge/build_kb.py --query 关键词` 检索）

## 输出
- `model_candidates.md`：至少 1 个基线 + 2 个候选（复杂度递增），每个含 14 项
- `model_spec.json`：每个候选的机器可读定义
  ```json
  {"id":"M1","name":"...","family":"regression|ode|optimization|...","assumptions":["A1"],
   "variables":[{"symbol":"β","meaning":"","unit":""}],
   "equations":["..."],"parameters":[{"name":"α","prior":"","estimate":"CV"}],
   "objective":"","constraints":["..."],"solvability":"","identifiability":"",
   "validation_plan":["..."],"failure_modes":["..."],"complexity_level":1,"interpretability":0.9}
  ```

## 工作流
1. **检索知识库**：`python3 knowledge/build_kb.py --query <模型族>`；读模型条目的 14 字段与失效条件。
2. **从问题结构化**：写出保守的平衡/守恒/几何/统计关系；先落数学基线（均值/线性/守恒）。
3. **候选生成**：每族给 1 个候选；说明为什么适合问题特征（样本量/维度/时空/非线性/约束）。
4. **逐候选检查**：
   - 假设是否可检验、是否与数据冲突
   - 变量/参数可识别性（共线、不可观测、尺度）
   - 可解性（闭式/数值/优化；时间与算力）
   - 失效条件与边界
5. **模型对比**：列对比表（假设强度、数据需求、可解释性、计算成本、预期外推能力、风险）。
6. **明确不需要的模型**：例如“小样本不做深度网络”，写出理由。
7. **物理/现实意义**：每个方程解释变量与机制；区分模型定义量与观测量。
8. **交接**：`model_spec.json` 给 MCM-08 实现、MCM-11 竞争、MCM-07 验证。

## 质量门
- [ ] 至少 1 基线 + 2 候选；复杂度递增
- [ ] 每个候选 14 项完整（原理/适用/假设/表达式/参数/估计/求解/Python/MATLAB/优点/缺点/失效/案例/检验/扩展）
- [ ] 假设可检验；参数可识别；可解性有说明
- [ ] 明确模型选择依据与何时放弃
- [ ] 无“因为流行所以用”的模型
- [ ] 符号与 MCM-01 一致

## 协作
- 上游：MCM-01/02/04；下游：MCM-05/06/07/08/11/09
- 由 `modeler` 角色完成；独立验证 Agent 复核假设与可识别性
- 规范：数学符号标准、实验标准
