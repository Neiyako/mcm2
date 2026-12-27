# MCM 2.0 Skills 目录与契约

所有 Skill 位于 `skills/MCM-XX-*/SKILL.md`；同时安装到 OpenClaw workspace `skills/mcm/`（见 `docs/MIGRATION_AND_RETIREMENT.md`）。
每个 Skill 含：角色/边界、输入、输出、工作流、质量门、协作与规范。

| Skill | 名称 | 输入 | 核心输出 | 质量门要点 |
|---|---|---|---|---|
| MCM-01 | Problem Analysis | 题面/附件/规则 | `problem_formulation.md`、`problem_spec.json` | 子问题/变量/约束/歧义≥2解释 |
| MCM-02 | Literature Research | 问题、关键词 | `literature_review.md`、`references.bib`、`literature_cards.json` | DOI/来源核验、方法提取、去重 |
| MCM-03 | Mathematical Modeling | spec、审计、文献 | `model_candidates.md`、`model_spec.json` | ≥1基线+2候选、14字段、可识别/可解 |
| MCM-04 | Statistical Analysis | 原始数据、spec | `data_audit.json/md`、`stats_report.md` | 填充值判据、共线、重采样单位 |
| MCM-05 | Machine Learning | 候选、切分 | `ml/models_manifest.json`、`ml/metrics.csv` | 基线、≥2族、无泄漏、非默认DL |
| MCM-06 | Optimization | 变量/目标/约束 | `optimization/model.md/results.json/sensitivity.csv` | 变量域、最优性间隙、敏感性 |
| MCM-07 | Model Validation | 独立数据/预测 | `validation/validation_report.md`、`verdicts.json` | ≥4条独立验证、阈值、失败保留 |
| MCM-08 | Scientific Computing | model_spec/优化 | `src/`、`runs/*/manifest.json`、`tests/`、`run_all.sh` | 可复现、无泄漏、测试由用户运行 |
| MCM-09 | Scientific Visualization | 结果表/验证 | `figures/*`、`manifest.json`、`captions.md` | 代码可重生成、灰度可辨、服务论证 |
| MCM-10 | Academic Writing | 全部证据/ledger | `paper/main.tex`、`numbers.tex`、`AI_DISCLOSURE.md` | 数字来自ledger、论证五问、引用真实 |
| MCM-11 | Model Selection | 候选项/指标 | `model_competition.csv`、`selection_decision.md` | 基线、CI、复杂度收益、聚合指标 |
| MCM-12 | Paper QA | 论文/证据/规则 | `qa/qa_report.json`、`fix_list.md`、`submission_checklist.md` | 公式/符号/一致性/引用/合规全检 |

## 协作链路（与 `mcm2.workflow.TASKS` 对应）

```
T1 问题定义 ─┬─ T3 数据审计 ─┬─ T4 候选模型 ─ T5 选择协议 ─ T6 实现 ─┬─ T8 独立验证 ─ T9 图 ─┐
T2 文献 ─────┘                └─ T7 优化 ───────────────────────────┘                     ├─ T10 论文 ─ T11 审稿 ─ T12 最终QA
```

## 安装与加载

- 源目录：`/home/ayaka/projects/mcm-2.0/skills/MCM-XX-*`
- OpenClaw workspace 安装：`/home/ayaka/.openclaw/workspace/skills/mcm/mcm-XX-*`（小写目录 + 小写 frontmatter name）。
- 触发：描述中包含“数学建模/赛题分析/模型竞争/论文QA”等；或显式调用 skill 名。
- 旧 6 阶段 Skills（1start…6verity）已退役；见迁移报告。

## 使用约定

1. 先 `MCM-01` 冻结问题与符号，再进入建模；任何模型必须能追溯到 spec。
2. 项目根建立 `docs/standards` 的副本或引用；所有产物遵循六项标准。
3. 每个实验用 `mcm2.core.Experiment`，每个数字进 `NumberLedger`。
4. 不足/未执行如实写 `NOT_RUN`；禁止用“效果良好”替代证据。
