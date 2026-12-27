# 多智能体协作工作流（G）

定义在 `src/mcm2/workflow.py`，JSON 形式由 `mcm2.cli workflow --out agents/workflow.json` 生成。
本文件说明角色、任务 DAG、并行层、交接契约与验收。

## 1. 角色（11）

| 角色 | 职责 | 不做什么 |
|---|---|---|
| 主控 Agent (lead) | 解析任务、建 DAG、分配、整合、最终验收 | 不替其他 Agent 编造结论 |
| 数学分析 Agent | 题意形式化、变量/约束/目标、可解性、符号一致 | 不选具体算法 |
| 文献研究 Agent | 检索/核验元数据、提取方法/局限、研究空白（待验证） | 不虚构 DOI/结论 |
| 数据分析 Agent | 审计、缺失/异常、物理一致性、泄漏检查、描述统计 | 不改原始数据 |
| 数学建模 Agent | 候选模型、假设、方程、选择依据 | 不写死模型实现 |
| 算法开发 Agent | 可复现代码、测试、日志、种子、配置 | 不跑用户质量门 |
| 优化求解 Agent | 优化模型、求解器、敏感性、结果解释 | 不宣称无证明的最优 |
| 科研绘图 Agent | 期刊级图、可复现、灰度可辨、服务论证 | 不做装饰图 |
| 学术写作 Agent | 按证据写论文、数字账本、披露 AI | 不造数字/结论 |
| 独立验证 Agent | 独立重算、阈值判定、失败解释 | 不照搬建模 Agent 自述 |
| 论文审稿 Agent | 按 MCM 评分维度审稿、查逻辑跳跃/过度声称 | 不放过 FAIL/NOT_RUN |

## 2. 任务 DAG（12 任务）

```
T1 问题定义 ─┬─ T4 候选模型 ─ T5 选择协议 ─ T6 实现 ─┬─ T8 独立验证 ─ T9 图 ─┐
T2 文献 ─────┘     └──────── T7 优化 ────────────────┘                      ├─ T10 论文 ─ T11 审稿 ─ T12 最终QA
T3 数据审计 ────────┘                                                      │
```

- 每个任务有 owner、depends_on、outputs、acceptance（见 `agents/workflow.json`）。
- 并行层由 `parallel_layers()` 计算：T1/T2/T3 并行；T4/T6/T7 部分并行；T9/T8 可部分并行；T10 汇聚。
- 同一文件只有一个 owner；跨角色修改必须回写变更记录与证据路径。

## 3. 交接契约

统一产物路径（项目根）：

```
problem_spec.json
data_audit.json + data_audit.md
literature_review.md + references.bib + literature_cards.json
model_candidates.md + model_spec.json
configs/*.json
runs/<run_id>/manifest.json + metrics.json + run.log
validation/verdicts.json + validation_report.md
figures/manifest.json + fig*.pdf/png + captions.md
paper/main.tex + numbers.json + numbers.tex + references.bib + AI_DISCLOSURE.md
qa/qa_report.json + fix_list.md
```

每个交接必须含：输入哈希、配置、种子、输出路径、verdict、未解决项。
`mcm2.core.Experiment` 是唯一运行记录入口。

## 4. 独立验证规则

1. 验证 Agent 必须从原始预测/数据重算至少 3 个关键数字，不得只读建模 Agent 的表格。
2. 关键差异必须记录并调查；不得以“模型不同”掩盖 bug。
3. 验证 Agent 有权判定 FAIL；主控 Agent 不得无证据改判 PASS。
4. 若验证依赖未提供数据/算力，写 `NOT_RUN` 并说明所需条件。

## 5. 与 OpenClaw 的衔接

- 角色描述对应 `agents/roles.yaml`；`skills/MCM-*` 提供各阶段方法。
- 当前以声明式 DAG + 人工/主控调度执行；未宣称已接入自动调度器。
- OpenClaw 可用 subagent 执行独立角色，但主控必须汇聚并验收；不得让同一子代理既建模又独立验证。
