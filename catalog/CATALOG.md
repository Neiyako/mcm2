# MCM 2.0 收录列表（Skills + MCP Tools）

- Skills: **12**
- MCP tools: **10**（server `mcm2`，stdio）

## Skills

| # | Name | 说明 | 源文件 |
|---|---|---|---|
| 1 | `mcm-01-problem-analysis` | 赛题解析与数学问题定义：任务拆解、变量/约束/目标、歧义假设预检，产出 problem_formulation.md 与 problem_spec.json。 | `skills/MCM-01-problem-analysis/SKILL.md` |
| 2 | `mcm-02-literature-research` | 学术文献检索与核验：用 OpenAlex/Crossref/Semantic Scholar 检索、提取方法/数据/局限，产出带证据状态的 literature_review.md 与 references.bib。 | `skills/MCM-02-literature-research/SKILL.md` |
| 3 | `mcm-03-mathematical-modeling` | 从问题出发提出候选数学模型：假设、变量、方程、可识别性/可解性、方案对比与选择依据，产出 model_candidates.md/model_spec.json。 | `skills/MCM-03-mathematical-modeling/SKILL.md` |
| 4 | `mcm-04-statistical-analysis` | 数据审计与统计分析：描述统计、缺失/异常/填充值、相关性/共线性、假设检验、回归诊断、Bootstrap/置信区间，产出 data_audit.json 与 stats_report.md。 | `skills/MCM-04-statistical-analysis/SKILL.md` |
| 5 | `mcm-05-machine-learning` | 机器学习建模与模型竞争：线性/树/集成/GP/MLP/时空/物理约束；先基线与简单模型，按数据与可解释性选择，禁止默认深度学习。 | `skills/MCM-05-machine-learning/SKILL.md` |
| 6 | `mcm-06-optimization` | 优化建模与求解：LP/MILP/非线性/多目标/鲁棒/随机/动态规划/网络/资源分配，含敏感性、对偶与最优性说明。 | `skills/MCM-06-optimization/SKILL.md` |
| 7 | `mcm-07-model-validation` | 模型可信性验证：时间/空间外推、交叉验证、独立数据、残差、敏感性、消融、不确定性量化、鲁棒性；给出带阈值的 PASS/FAIL 结论。 | `skills/MCM-07-model-validation/SKILL.md` |
| 8 | `mcm-08-scientific-computing` | 科研代码工程：模块化、类型标注、docstring、日志、配置、随机种子、并行、内存、可复现实验与运行清单。 | `skills/MCM-08-scientific-computing/SKILL.md` |
| 9 | `mcm-09-scientific-visualization` | 论文级科研绘图：统一字体/线宽/配色/灰度可辨，生成框架图、路线图、流程图、模型结构、分布/相关/拟合/残差/时序/空间/敏感性/不确定性/对比/消融图。 | `skills/MCM-09-scientific-visualization/SKILL.md` |
| 10 | `mcm-10-academic-writing` | 学术论文写作：按 MCM 结构组织摘要/引言/模型/验证/敏感性/结论，数字由 ledger 注入，论证严密，区分事实假设推论，合规披露 AI。 | `skills/MCM-10-academic-writing/SKILL.md` |
| 11 | `mcm-11-model-selection` | 独立模型选择与比较：先基线后复杂度，按理论合理性/数据适配/预测解释/可解释性/泛化/成本/稳定性/不确定性/可复现性综合评分，产出 selection_decision.md。 | `skills/MCM-11-model-selection/SKILL.md` |
| 12 | `mcm-12-paper-qa` | 论文最终质量控制：检查公式/符号/导数/代码公式一致/图表一致/数据来源/引用真实/结论支持/逻辑跳跃/过度声称/提交规范，产出 qa_report.json。 | `skills/MCM-12-paper-qa/SKILL.md` |

## MCP Tools

| # | Tool | 说明 |
|---|---|---|
| 1 | `mcm2_info` | Show MCM 2.0 version, knowledge-base counts, skills and MCP tool list. |
| 2 | `mcm2_kb_search` | Search the MCM 2.0 knowledge base (models, algorithms, papers, failures, datasets). |
| 3 | `mcm2_skills_catalog` | List the 12 MCM 2.0 skills with descriptions and paths. |
| 4 | `mcm2_audit_csv` | Audit a CSV/TSV/Parquet file: shape, missingness, duplicates, ranges and constant columns. |
| 5 | `mcm2_workflow_plan` | Return the multi-agent workflow DAG (roles, tasks, topological order, parallel layers). |
| 6 | `mcm2_fit_regression` | Fit a regression model (mean/ols/ridge/lasso/lightgbm/random_forest) on a CSV with a chronological split. |
| 7 | `mcm2_conformal` | Compute split conformal intervals from calibration/test arrays and report coverage/width. |
| 8 | `mcm2_paper_audit` | Static audit of a LaTeX paper: placeholders, figure paths, citations, number macros. |
| 9 | `mcm2_plot_templates` | List available MCM 2.0 plotting template functions. |
| 10 | `mcm2_environment` | Show runtime environment snapshot (Python, packages, git commit). |

## 部署

```bash
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -e '.[mcp]'
.venv/bin/python scripts/build_catalog.py
bash scripts/deploy_local.sh
```
