# MCM 2.0 架构与交付物

> 版本 2.0.0 · 2026-12-27 · 主线分支 `feat/mcm2-rebuild`

## 1. 设计目标

把 MCM 从「零散竞赛辅助 Skills」升级为「可验证、可复现、可迁移的数学建模科研基础设施」：

1. **知识可继承**：旧技能、MCMtools、E-2026-CWS 的有效知识进入结构化知识库，而非丢失或继续堆补丁。
2. **模型可竞争**：先基线、再候选、用统一协议比较；不默认 XGBoost/深度学习。
3. **结论可验证**：时间/空间切分、块 bootstrap、共形区间、消融、敏感性、误差传播。
4. **工程可复现**：统一 Python 工具链、实验 manifest、数字账本、期刊级绘图。
5. **协作可编排**：12 个 MCM Skills 与 11 个角色 + 任务 DAG，职责/输入输出/验收明确。

## 2. 目录与组件

```
mcm-2.0/
├── docs/                       审计/架构/标准/报告/维护
│   └── standards/              6 项全局标准
├── knowledge/                  SQLite + FTS5 知识库 + 可读索引 + 构建脚本
├── skills/MCM-01..12/         新 MCM Skills（每个含 SKILL.md）
├── src/mcm2/                   统一 Python 科研工具链
├── templates/
│   ├── figures/gallery/        18 个绘图模板（PNG+PDF）
│   └── paper/{mcm-en,mcm-zh}/  可编译论文模板
├── stress/E-2026-CWS/          压力测试（数据/脚本/图/论文/QA）
├── agents/                     角色与任务 DAG
├── catalog/                    Skills + MCP tools 收录列表（CATALOG.md / JSON）
├── deploy/                     MCP 客户端配置示例
├── tests/                      单元测试（由用户运行）
└── history/                    历史归档解压副本与旧技能备份（不进 Git）
```

## 3. 交付物映射（A–J）

| 交付 | 内容 | 位置 | 验收证据 |
|---|---|---|---|
| A 新 Skills 体系 | MCM-01…MCM-12，输入/输出/质量门/协作 | `skills/`、`docs/SKILLS.md` | 12 个 SKILL.md；已装到 OpenClaw workspace skills（见下） |
| B 重构建模知识库 | 12 基础 + 18 模型（14 字段）+ 16 算法 + 16 核验文献 + 4 数据集 + 9 失败案例 + 8 关系 | `knowledge/`、`knowledge/INDEX.md` | `knowledge/build_kb.py` 构建 75 条目，无缺字段 |
| C 统一 Python 工具链 | data/stats/models/validation/optimization/algorithms/applied/plotting/report/workflow | `src/mcm2/` | CLI 冒烟、压力测试全流程实际调用 |
| D 论文写作规范 | 结构、论证模板、语言、引用、数字账本、QA | `docs/standards/MCM_PAPER_WRITING_STANDARD.md`、`templates/paper/` | 15 页示例论文 + 两套可编译模板 |
| E 绘图模板库 | 18 个函数模板（框架/流程/分布/相关/拟合/残差/时序/空间/等值线/3D/敏感性/不确定性/对比/消融/Pareto/校准） | `src/mcm2/plotting.py`、`templates/figures/gallery/` | `plot-gallery` 生成 18 图、36 文件 |
| F 模型选择与验证体系 | 模型梯队、选择维度、消融/共形/bootstrap/总量传播 | `docs/MODEL_SELECTION.md`、`skills/MCM-07/11`、`validation.py` | 压力测试模型竞争表与 verdicts |
| G 多智能体工作流 | 11 角色、12 任务 DAG、并行层、交付契约 | `agents/`、`docs/MULTI_AGENT_WORKFLOW.md`、`workflow.py` | `mcm2.cli workflow` 输出 DAG/层 |
| H 压力测试报告 | E-2026-CWS 全流程重跑、新旧对比、诊断 | `stress/E-2026-CWS/`、`docs/STRESS_TEST_REPORT.md` | 14 图、模型表、验证报告、论文、QA PASS |
| I 迁移与删除报告 | 资产清单、有效知识抽取、备份、删除、注册表清理 | `docs/MIGRATION_AND_RETIREMENT.md`、`history/legacy-skills-20261227.tar.gz` | 删除前后引用检查 |
| J 测试/版本/维护 | 测试报告（未运行 pytest）、CHANGELOG、维护计划 | `docs/TEST_REPORT.md`、`CHANGELOG.md`、`docs/MAINTENANCE_PLAN.md` | 逐项列出 NOT_RUN 与验收标准 |

## 4. 工具链分层

- **数据层** `mcm2.data`：CSV 读取、列审计、填充值判据、热力学一致性、时间切分、块 bootstrap 索引。
- **统计层** `mcm2.stats` / `applied`：描述统计、相关/检验、bootstrap、回归诊断、ODE、熵权/TOPSIS/AHP、排队、马尔可夫、零和博弈、IDW、共轭贝叶斯。
- **模型层** `mcm2.models`：均值基线、OLS/Ridge/Lasso/ElasticNet、RF、HistGBDT、LightGBM、XGBoost、MLP；指标与选择评分。
- **验证层** `mcm2.validation`：时间序列 CV、split conformal、分组共形、残差分层、消融、OAT 敏感性、三态判定。
- **优化层** `mcm2.optimization` / `algorithms`：LP/MILP、分配、背包 DP、网络流、Pareto、GA/PSO/SA/贝叶斯优化、数值积分/微分、蒙特卡洛、并行 map。
- **表达层** `mcm2.plotting` / `report`：统一风格 + 18 模板；NumberLedger + LaTeX 审计。
- **编排层** `mcm2.workflow`：角色与任务 DAG。
- **接口层** `mcm2.mcp_server`：stdio MCP 服务，10 个工具（知识库检索/数据审计/回归/共形/论文审计/工作流/目录/环境）；
  路径白名单 `MCM2_ALLOWED_ROOTS`，不写文件、不联网、无 shell。

## 5. 环境

- Python 3.13.5（`python3 -m venv --system-site-packages .venv`，editable 安装 `mcm2`）。
- 已验证可用：numpy/scipy/pandas/polars/sympy/statsmodels/sklearn/xgboost/lightgbm/catboost/torch/optuna/matplotlib/seaborn/plotly/networkx/geopandas/skimage。
- 缺失但不阻塞：cvxpy、pulp、pyomo、ortools、shap（知识库中标记，按需安装；不盲目堆积）。
- 硬件：4 核 / 13 GB / 无 GPU；测试全程在 CPU 上完成。

## 6. 非目标与边界

- 不构建无价值的“AI 包装”；不伪造研究过程/数据/结论。
- 不把本工具链作为通用自动建模平台；它提供标准、接口与验证，不替代人的判断。
- 空间统计、多点验证等未执行项显式标注 NOT_RUN；不声称未验证能力。
