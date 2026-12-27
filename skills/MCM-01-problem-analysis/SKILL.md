---
name: mcm-01-problem-analysis
description: 赛题解析与数学问题定义：任务拆解、变量/约束/目标、歧义假设预检，产出 problem_formulation.md 与 problem_spec.json。
---

# MCM-01 Problem Analysis

## 角色与边界
把自然语言题面转成**可检验的数学问题定义**。不建具体模型（交 MCM-03），不写论文（MCM-10），不做数据清洗（交 MCM-04 的数据审计入口）。

## 输入
- 题面（PDF/Markdown/TeX）、附件说明、数据字典
- 竞赛类型与当届规则（页数/语言/AI 披露）
- 用户偏好（语言、排版引擎、子问题数量）

## 输出（写入项目根）
- `problem_formulation.md`：题意、子问题、变量、约束、目标、歧义与假设、评价指标、子问题依赖
- `problem_spec.json`：机器可读契约
  ```json
  {
    "problem_id": "E-2026-CWS",
    "subproblems": [{"id": "a", "goal": "...", "inputs": [], "outputs": [], "metrics": [], "depends_on": []}],
    "variables": [{"symbol": "q_c", "meaning": "", "unit": "kg kg-1", "type": "state|decision|parameter"}],
    "assumptions": [{"id": "A1", "statement": "", "justification": "", "sensitivity": "high|medium|low"}],
    "constraints": [],
    "data_requirements": [],
    "open_ambiguities": []
  }
  ```

## 工作流
1. **逐句读题**：只把明确编号/明确提问的项列为子问题；小问、背景、提交要求不单列。
2. **对象抽象**：明确研究对象（区域/个体/系统）、时空范围、分辨率、单位约定。
3. **变量表**：区分状态变量、决策变量、参数、目标量；每个符号带单位与索引。
4. **目标与约束**：每个子问题写 `目标函数/评价指标` 与 `约束`；无明确目标时提出可检验代理指标并标注为假设。
5. **歧义预检**（必须）：对影响结果的模糊表述给出 ≥2 种解释，做量纲/快速验算/逻辑递进判断，写明采用哪种及理由。禁止跳过。
6. **数据需求**：列出需要检查的字段、范围、时间覆盖、缺失机制、潜在泄漏。
7. **子问题依赖**：画 DAG（`subproblem_dag`），标出共享变量/中间结果。
8. **自检**：每个结论可回到题面；不臆造字段/数值/要求；未决问题列入 `open_ambiguities`。

## 质量门
- [ ] 子问题数量与题面一致，无漏问/多问
- [ ] 每个子问题有目标、输入、输出、指标、约束
- [ ] 所有符号有定义与单位；压力/单位约定显式声明
- [ ] 歧义有≥2解释与选定理由
- [ ] 不含具体模型选择（留给 MCM-03/11）
- [ ] `problem_spec.json` 通过 JSON 解析

## 协作
- 下游：MCM-02 文献、MCM-03 建模、MCM-04 统计/数据审计、MCM-11 选择
- 主控 Agent 在 T1 验收；独立验证 Agent 可复核变量/约束一致性
- 规范：`docs/standards/MCM_MATHEMATICAL_NOTATION_STANDARD.md`
