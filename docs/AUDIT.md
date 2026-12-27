# MCM 2.0 阶段一：历史资产全面盘点与审计

> 盘点日期：2026-12-27 · 盘点范围：garbage-king 本机（`/home/ayaka`、`/mnt` 挂载盘、云盘实体、`~/.ayaka` 技能库、记忆库、Command Center 元数据）
> 原则：先只读盘点，不修改、不删除；每项资产给出位置、规模、用途、质量判断与迁移建议。

## 0. 结论摘要

| 资产族 | 规模 | 现状 | 处置建议 |
|---|---|---|---|
| 旧 MCM Skills（agent-skills 9 个目录） | 418 文件 / 约 12.1 MB | SKILL.md 可读；流程/模板有效；无统一证据链、无模型竞争、无知识库；与 archive 完全重复 | **提取有效知识后退役删除**，备份进 `history/legacy-skills-20261227.tar.gz` |
| MCMtools 归档 | 101 模板 + 62 个 Python 文件（20 628 行）+ 23 个测试 | 设计成熟（结果原子、审计、模板库），但为 Mac 时期产物、未在本机运行验证 | **作为模板与工程思想来源迁移**；不直接作为新体系运行依赖 |
| E-2026-CWS 区域云水资源版 | 题面 + 55 MB 交付数据 + 参考答案 + 155 个归档文件 | 数据/题面/答案键齐全；**区域版没有成稿论文**（旧论文是“稀疏观测/仿真器”英文赛题版） | **作为新体系第一号压力测试**，重新跑实验，不引用旧结论当答案 |
| 旧 `_references/math_modeling_norms.md` | 30 KB | 建模规范/美赛写作规范有参考价值；部分表述与现行规则需再核 | 抽取进 `docs/standards/` 与新 Skills，原文件退役 |
| `mathmodel-figure-templates` | 26 文件 / 10.5 MB（11 个模板 + 预览） | 可运行的 matplotlib 复刻脚本；默认模拟数据，视觉风格偏“复刻热点图” | 保留为历史参考；新体系用 `mcm2.plotting` 重建期刊级模板 |
| 记忆与注册表引用 | `~/.ayaka/registry/skills.json`、`skills-registry.md`、`memory/hippo/protocols/skills-registry.md` | 注册表仍指向旧路径；记忆里的 Mac 路径已失效 | 迁移完成后统一清理注册项并写回新索引 |

**未发现**：本机不存在独立的 `MCMtools` 工作副本（只有云盘归档）、不存在区域版 E-2026-CWS 成稿论文、不存在旧 MCM 知识库 SQLite。以上均如实记为 `NOT_FOUND`，不臆造。

---

## 1. 资产来源与位置

### 1.1 旧 MCM Skills（活动目录）

根：`/home/ayaka/.ayaka/skills-library/agent-skills/`

| 名称 | 文件数 | 字节 | 用途（读取 SKILL.md 核实） |
|---|---:|---:|---|
| `1start-mathmodel` | 1 | 6 103 | 数学建模竞赛总控入口：询问偏好（排版引擎/赛题/语言）、生成 plan.md/todo.md、按阶段调用后续 skill |
| `2analysis-modeling` | 1 | 3 976 | 赛题分析与建模设计：子问题拆解、假设敏感性预检、数据理解、建模报告与代码任务清单 |
| `3coding-visual` | 1 | 3 526 | 编程实现与图表生成（需读原文核对具体约束） |
| `4drawio` | 1 | 5 810 | 概念图/流程图/架构图（drawio） |
| `5writing` | 383 | 1 516 005 | 论文撰写；含 34 套中文/英文 Typst/LaTeX 模板 |
| `6verity` | 2 | 31 530 | 论文验收：章节、图表引用、数值一致性、占位符、可复现性、编译 |
| `_references` | 2 | 30 838 | 共享规范知识库 `math_modeling_norms.md` |
| `doctor` | 1 | 7 528 | 环境/模板自检 |
| `mathmodel-figure-templates` | 26 | 10 508 631 | 11 个 matplotlib 科研图模板（SHAP 组合图、云雨图、ROC、泰勒图等） |

合计 9 个目录、418 个文件、约 12.1 MB。

### 1.2 重复副本（archive 与 variants）

- `/home/ayaka/.ayaka/skills-library/agent-skills-archive/` 下存在同名的 9 份副本（大小一致）。
- `agent-skills-archive/.variants/` 下至少 3 组历史变体：`_config_agent_skills`、`legacy-20261120-103216492Z`、`legacy-2026-11-02`。
- 注册表 `~/.ayaka/registry/skills.json` 中同时存在带 `agent-` 前缀的重复项（例如 `agent-1start-mathmodel`、`agent-mathmodel-figure-templates`）。
- 判断：**重复资产，不产生额外知识**；迁移时只保留一份来源，退役时一并清理。

### 1.3 MCMtools（云盘归档）

- 实体：`/home/ayaka/ayaka/services/cloud/data/u_owner/95ce2476dc1f4841ab51c8e024db58c9`
- 云盘记录：`file-639af2323e864269`，`Desktop__MCMtools.tar.part-000`，60 416 000 B
- 解压位置：`history/extracted/Desktop/MCMtools/`
- 结构：
  - `core/mcmcore/`：62 个 Python 文件，20 628 行；含 `compiler/`（数字宏/渲染/解析）、`schemas/`、`figures.py`、`mcmplot.py`、`paperkit.py`、`validate.py`、`runner.py`、`store.py` 等。
  - `core/tests/`：23 个测试文件。
  - `templates/`：101 个模板 — figures 38、models 17、tables 13、experiments 9、paper 8、code 16。
  - 文档：`README.md`、`MCMtools_model_and_workflow_spec.tex`、`MCMtools_Paper_Hand_Guide.tex`、`建模编码协作.pdf`、`论文手.pdf`。
- 质量判断：
  - **有效经验**：结果原子（一个数字一个来源）、论文宏引用、编译前审计、模板分类、三手分工（建模/代码/论文）。
  - **局限**：与具体比赛项目目录强耦合；依赖本地 Python/TeX 环境；未在垃圾之王实测；其“101 模板”中的绘图偏样式模板，不构成科研验证能力。
  - **未验证**：本机未执行其测试/启动器，不宣称可用。

### 1.4 E-2026-CWS 归档（云盘归档）

- 实体：`/home/ayaka/ayaka/services/cloud/data/u_owner/96e63582c271496c93807246a429e735`
- 云盘记录：`file-b79ed85d12b54007`，`Downloads__cwsim_mcm_20261109.tar.part-000`，146 329 600 B
- 解压位置：`history/extracted/Downloads/cwsim_mcm_20261109/`
- 155 个文件，约 146 MB。内容分两支：

#### A. 区域云水资源版（本次压力测试目标）

- 题面：`mcm_dataset/problem/E-2026-CWS_题面.tex/.pdf`（六问：数据审计、云水模型、总量、验证、预算配置、资源调度）
- 交付数据：`mcm_dataset/delivered/`
  - `observations_2019-2022.csv` 210 384 行
  - `observations_2023.csv` 52 560 行（留出年）
  - `simulation_2015-2018.csv` 210 384 行（历史仿真产品）
  - `station_register.csv` 9 行、`region_and_constants.csv` 18 行
  - `target_definition.md`、`数据说明.md`、`provenance.json`
- 参考答案：`mcm_dataset/teacher/answer_key.md`、`baseline_solution.py`、`ceiling_note.md`、`REBUILD.md`
- 参考数值产物：`mcm_dataset/reference/resource_*.csv|json` 与 `surrogate_metrics.csv` 等
- 旧实现：`pipeline/mcm_resource.py`、`pipeline/s3_simulate.py` 等（Mac/Windows 时期，依赖 DBAS/AtmosGen 外部仓）
- **没有区域版最终论文**；`paper/mcm_paper_zh.tex` 与 `mcm_paper.pdf` 是另一道“稀疏观测 + 仿真器”题目的成稿。

#### B. 稀疏观测/仿真器版（历史参考）

- `mcm_dataset/data/`（`real_calibration_2019_2022.csv` 等三表）
- `paper/mcm_paper_zh.tex`（24 KB，中文译本）、`mcm_paper.tex`（英文）
- `experiments/` 11 个实验（bias_E0/E1、e1_mlp…e5e_mixE）与 `metrics.json`
- `reports/fact_sheet.json`、`numbers.tex`、5 张 300 dpi 图
- `pipeline/` 20 个 Python 文件（采集、仿真、训练、分析、报告）

### 1.5 其他关联资产

- `~/.ayaka/skills-library/agent-skills-archive/nature-*`：论文写作/文献/绘图类技能（通用科研能力，非 MCM 专属），新体系只借鉴方法，不改动其本体。
- `~/.ayaka/registry/skills.json`：311 条技能记录（旧 MCM 9 条 + 重复项）。
- `~/.openclaw/workspace/memory/hippo/protocols/skills-registry.md`：记录了旧 MCM 技能，但路径指向 Mac `/Users/apple/Developer/agent-skills-archive/...`，**在垃圾之王上已失效**。
- 记忆 `project-portfolio.md` / `work-map.md` 提到 MCMtools 但只有历史状态与 Mac 路径，**本机无工作副本**。
- 可用运行环境：Python 3.13.5；numpy/scipy/pandas/polars/sympy/statsmodels/sklearn/xgboost/lightgbm/catboost/torch/optuna/matplotlib/seaborn/plotly/networkx/geopandas/skimage 已装；**cvxpy/pulp/pyomo/ortools/shap 缺失**（见工具链阶段按需安装）。
- 磁盘：`/` 402 GB 可用；无 NVIDIA GPU；4 核 / 13 GB 内存。

---

## 2. 知识有效性审查

### 2.1 已验证的有效知识

| 知识 | 证据 | 去向 |
|---|---|---|
| 竞赛四天工作流（选题→分析→建模→代码→图→论文→验收） | 旧 6 阶段 SKILL.md 与 MCMtools 文档一致；E-2026-CWS 完整流程可复现 | 保留为 MCM-01…12 工作流主干 |
| 结果原子与数字宏 | MCMtools `compiler/numbers.py`、`paperkit.py`；旧 `numbers.tex` 机制 | 写入 `MCM Writing Standard` 与 `mcm2.report` |
| 块重采样 + 再接湿合成器规格 | `target_definition.md` 公开规格；`s3_simulate.py` 实现；参考数据存在 | 进入知识库 Model/Algorithm 条目，压力测试重写 |
| 可达上界/效率口径 | 目标量定义 + `ceiling_note.md`（含 0.678 vs 0.694 口径差异） | 进入 `MCM-07` 与验证标准 |
| 时空切分与块 bootstrap | 题面陷阱说明 + 旧 pipeline 做法 | 写入 `MCM-07`、`mcm2.validation` |
| 共形预测、误差分层、预算定价公式 | 题面 + 旧 `resource_summary.json` 可核对 | 进入知识库方法与压力测试 |
| 论文模板族（34 套 Typst/LaTeX） | 旧 5writing 模板目录；本机 TeX Live 可用 | 归档并抽取 2 套为 2.0 模板（MCM 英文 + 国赛中文），旧模板随技能退役 |

### 2.2 需要重新验证的知识

| 项 | 原因 | 计划 |
|---|---|---|
| MCMtools 的 101 模板 | 只看到文件清单，未在本机执行其代码 | 抽样迁移机制；不直接依赖其运行时 |
| 旧 `mathmodel-figure-templates` 的 11 个图 | 脚本使用模拟数据；视觉风格是复刻 | 重新设计 `mcm2.plotting`，旧图作为参考 |
| 旧论文中的数值结论 | 属于“稀疏观测版”，不是区域版题面；且题面要求重新跑实验 | 不引用为答案；只在报告中做方法对比 |
| `_references` 中的美赛规范 | 需核对 COMAP 现行规则与 AI 披露要求 | 写入标准时只保留通用学术规范，规则要求以当届官网为准 |
| 旧 6 阶段 skill 的模型选择 | 未规定基线/候选模型/失败条件 | 由 MCM-11 重建模型竞争机制 |

### 2.3 已过时的内容

- 注册表与记忆中的 Mac 绝对路径（`/Users/apple/Developer/agent-skills-archive/...`）。
- 旧 6 阶段工作流把“4drawio 画流程图”“3coding-visual 出图”拆得过细，与现代 Python 绘图栈和本次“论文级科学表达”目标不匹配。
- 旧 5writing 的模板族数量大但无统一字体/线宽/色彩/灰度标准，也无“图必须服务论证”的硬约束。
- MCMtools 的桌面 App 打包（`.app`）与 LR 说明属于 Mac 使用场景，不作为新体系架构。

### 2.4 发现的问题与风险（只陈述可核实项）

1. **重复与引用漂移**：旧技能在 `agent-skills` 与 `agent-skills-archive` 双份存在；注册表 311 条中包含重复前缀项；记忆中的路径失效。
2. **缺少验证闭环**：旧 6 阶段 skill 有 `6verity` 检查，但没有统一实验记录、模型对比表、失败记录和可复现环境清单。
3. **缺少模型选择机制**：旧 `2analysis-modeling` 直接进入建模方案，没有“先基线、再候选、再竞争”的流程。
4. **缺少知识库**：数学基础、模型、算法、文献没有结构化索引；经验停留在 Markdown 叙述。
5. **文献不可追溯**：旧规范中的参考文献未附 DOI/来源追踪；新体系必须给出核验状态。
6. **未完成研究**：区域云水资源版只有题面、数据与参考答案，没有成稿论文；该缺口由本次压力测试补齐。
7. **环境缺包**：`cvxpy/pulp/pyomo/ortools/shap` 缺失；按需安装并记录，不盲目堆积。
8. **依赖庞杂**：MCMtools 核心 62 文件、20k+ 行，直接继承会带来维护负担；只迁移机制与少量模板。

---

## 3. 资产迁移决策表

| 资产 | 是否迁移 | 迁移到 | 处置 |
|---|---|---|---|
| 6 阶段流程思想 | 是（重构） | `skills/MCM-01…12` | 旧目录删除 |
| `_references/math_modeling_norms.md` 中的通用规范 | 部分 | `docs/standards/*` | 原文件归档后删除 |
| 5writing 模板 | 少量抽取 | `templates/paper/` | 旧目录删除 |
| mathmodel-figure-templates | 仅参考 | `templates/figures/`（重写） | 旧目录删除 |
| MCMtools 模板/结果原子思想 | 是 | `templates/`、`mcm2.report` | 归档保留（不运行） |
| E-2026-CWS 区域版数据/题面/参考 | 是（作为测试） | `stress/E-2026-CWS/` | 原归档保留只读 |
| E-2026-CWS 旧 pipeline | 参考 | 新脚本重写 | 不直接调用 |
| 旧技能注册项 | 否 | 删除并写新注册表 | 清理 |
| 旧记忆路径 | 更新 | `MEMORY.md` / 记忆笔记补记 | 保留历史记录并标注失效 |

---

## 4. 资产清单数据（机器可读）

- 清单 JSON：`history/asset_inventory.json`（由本次盘点脚本生成）
- 归档校验：`history/ARCHIVE_SHA256SUMS.txt`
- 后续每阶段状态见 `docs/PROJECT_STATUS.md`。
