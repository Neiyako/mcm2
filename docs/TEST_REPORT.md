# 测试报告与验收（J）

> 规范：按用户指令，AI **不运行 pytest/ruff/mypy** 等质量门；测试由用户执行。本报告区分“已实跑脚本”和“未运行测试”。

## 1. 已实跑验证（证据）

| 验证 | 命令/脚本 | 结果 | 证据 |
|---|---|---|---|
| 工具链导入与 CLI | `python -m mcm2.cli version` | `mcm2 2.0.0` | 命令输出 |
| 绘图模板库 | `python -m mcm2.cli plot-gallery` | 18 图、36 文件（PNG+PDF） | `templates/figures/gallery/`、`gallery.log` |
| 知识库构建 | `python knowledge/build_kb.py` | 75 条目；模型 14 字段无缺；关系 8 | `knowledge/mcm_knowledge.db`、`INDEX.md` |
| 多智能体 DAG | `python -m mcm2.cli workflow` | 11 角色、12 任务、8 并行层 | `agents/workflow.json` |
| E-2026-CWS 数据审计 | `01_data_audit.py` | 215 文件/解析成功；填 8.064% | `stress/.../outputs/data_audit.json` |
| 仿真器审计 | `02_simulator_audit.py` | 6 变量保真度 + ACF + 重建对拍 | `simulator_audit.json`、`fidelity_by_variable.csv` |
| 模型竞争 | `03_model_competition.py` | 16 行结果；MLP 最优 | `model_competition.csv` |
| 独立验证 | `04_validation.py` | 10 条 verdicts（5 PASS/3 CONDITIONAL/2 NOT_RUN） | `validation/verdicts.json` |
| 区域总量 | `05_region_totals.py` | 年总量/季节/权重/LOO | `region_totals.json` |
| 配比预算 | `06_budget.py` | 五臂 + δ/散布/ρ* | `budget_decision.json` |
| 非负约束 | `08_nonnegative_constraint.py` | 线性头 vs softplus | `nonneg_constraint.json` |
| 论文编译 | `xelatex + bibtex` | 15 页 PDF，无未定义引用 | `paper/main.pdf` |
| 论文 QA | `10_qa.py` | PASS（tex audit CONDITIONAL_PASS，无 fail） | `qa/qa_report.json` |
| 旧技能退役 | `scripts/retire_old_skills.py` | 删 45 目录/2520 文件；注册 311→305 | `docs/MIGRATION_AND_RETIREMENT.md` |
| 新技能加载 | `openclaw skills list` | 12 条 `✓ ready` | 命令输出 |
| MCP 服务器 | `python scripts/mcp_smoke.py` | 10 工具，3 次工具调用通过 | 命令输出 |
| 健康检查 | `python scripts/healthcheck.py` | status PASS（9 项） | 命令输出 |

## 2. 未运行：pytest 测试套件（由用户执行）

测试文件（4 个，约 23 个测试函数）：

```bash
cd /home/ayaka/projects/mcm-2.0
.venv/bin/python -m pytest tests/ -q
```

覆盖内容：
- `tests/test_core_modules.py`：数据审计/填充值判据/热力学一致性/块 bootstrap 索引/统计区间/NumberLedger/tex audit。
- `tests/test_models_validation.py`：模型指标、均值基线 vs Ridge、时间折叠、blocked CV、split conformal 覆盖、分组共形、残差分层、三态判定。
- `tests/test_optimization_algorithms_workflow.py`：LP、背包 DP、分配、Pareto、GA、数值积分/微分/MC、集合覆盖、熵权/TOPSIS/AHP、排队、马尔可夫稳态、DAG。
- `tests/test_mcp.py`：MCP 工具数量/名称、路径白名单拦截、catalog 与 skills 一致性。

**状态：NOT_RUN（AI 未运行，由用户执行）。** 不声称测试通过。

## 3. 验收标准（用户可逐项打勾）

- [ ] `pytest tests/ -q` 全部通过（若有失败，保留失败并修复，不得跳过）。
- [ ] `bash stress/E-2026-CWS/run_all.sh` 从零跑通并生成 `paper/main.pdf` 与 `qa/qa_report.json`。
- [ ] `python -m mcm2.cli paper-audit stress/E-2026-CWS/paper/main.tex --ledger ... --bib ...` 无 FAIL。
- [ ] `python knowledge/build_kb.py` 输出 `missing_model_fields: []`。
- [ ] `openclaw skills list` 显示 12 个 `mcm-*` ready；旧 9 个技能不存在。
- [ ] 核对 `docs/MIGRATION_AND_RETIREMENT.md` 的备份 SHA-256 与回滚步骤。

## 4. 已知未覆盖/限制

- E2E 浏览器/移动端：不适用（本工程无 Web 前端）。
- 真实空间统计（变差函数/邻域检验）：3×3 网格退化，NOT_RUN。
- 多年留出：仅 2023，NOT_RUN。
- 性能压测：本机 4 核；RF 200 树耗时 236 s，已记录；未做更大规模压测。
- `.venv` 采用 `--system-site-packages`，未锁完整依赖版本；`environment_snapshot()` 记录实际版本，后续可导出 lockfile。
