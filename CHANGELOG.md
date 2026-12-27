# Changelog

## 2.0.0 — 2026-12-27

### Added
- **MCP server** `mcm2.mcp_server`（stdio，10 工具）：知识库检索、数据审计、回归拟合、共形区间、论文审计、工作流、技能目录、绘图模板、环境信息；文件访问受 `MCM2_ALLOWED_ROOTS` 限制。
- **生产部署**：`scripts/deploy_local.sh`、`install_skills.py`、`register_mcp.sh`、`healthcheck.py`、`mcp_smoke.py`、`Makefile`、`deploy/openclaw-mcp.json`、`docs/DEPLOYMENT.md`、`SECURITY.md`、MIT `LICENSE`。
- **收录列表**：`catalog/CATALOG.md`、`catalog/skills.json`（12）、`catalog/mcp-tools.json`（10）。
- 新工程 `mcm-2.0`：知识库、12 个 MCM Skills、统一 Python 工具链 `mcm2`、绘图/论文模板、压力测试。
- `knowledge/mcm_knowledge.db`：75 条目（12 基础、18 模型 14 字段、16 算法、16 核验文献、4 数据集、9 失败案例、8 关系）。
- 6 项全局标准：编码、绘图、数学符号、写作、实验、可复现。
- `mcm2` 模块：data/stats/models/validation/optimization/algorithms/applied/plotting/report/workflow。
- 18 个绘图模板（`templates/figures/gallery/`，36 文件）+ 中英论文模板（可编译）。
- E-2026-CWS 压力测试：数据审计、仿真器审计/重建、模型竞争、独立验证、区域总量、预算配比、非负约束、14 图、15 页论文、QA。
- 测试套件 3 文件（未运行，由用户执行）。
- 多智能体：11 角色、12 任务 DAG（`agents/`）。

### Changed
- 旧 MCM Skills 退役：删除 45 个目录（活动/archive/variants，2520 文件）；备份 `history/legacy-skills-20261227.tar.gz`。
- `.ayaka/registry/skills.json` 311→305（删 18、增 12 个 `mcm-01..12`）；manifest 293→275。
- `memory/hippo/protocols/skills-registry.md` 的旧 MCM 段更新为新路径。

### Fixed
- `mcm2.report.format_number` 整数尾零/科学计数法 `\ensuremath`；`NumberLedger` 宏名不含数字（避免与 `\eta` 冲突，键名改 `effEta`）。
- `audit_tex` 跟踪 `\input` 与 `\graphicspath`；E-2026-CWS 论文 14 图全部解析、13 条引用。

### Retired
- `1start-mathmodel`、`2analysis-modeling`、`3coding-visual`、`4drawio`、`5writing`、`6verity`、`_references`、`doctor`、`mathmodel-figure-templates` 及其重复副本。

### Test status
- 实跑：`run_all.sh` 各阶段脚本、`plot-gallery`、`build_kb.py`、`openclaw skills list`、论文编译与 `10_qa.py`（PASS）。
- NOT_RUN：`pytest tests/ -q`（AI 不运行，由用户执行）；空间变差函数；多年留出。
