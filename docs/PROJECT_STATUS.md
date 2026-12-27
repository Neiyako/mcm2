# MCM 2.0 项目状态

> 更新：2026-12-27 · 分支 `feat/mcm2-rebuild`（tag `v2.0.0-rc1` 指向 `1496107`；基线 `main` b70795c）
> 发布：https://github.com/Neiyako/mcm2 （`main` 合并提交 `63cdc5a`，tag `v2.0.0`；分支 `feat/mcm2-rebuild` 已推送）

## 阶段完成度

| 阶段 | 状态 | 证据 |
|---|---|---|
| 1 资产盘点与审计 | 完成 | `docs/AUDIT.md`、`history/asset_inventory.json`、`history/ARCHIVE_SHA256SUMS.txt` |
| 2 重构建模知识库 | 完成 | `knowledge/mcm_knowledge.db`（75 条目）、`knowledge/INDEX.md` |
| 3 重建 12 个 Skills | 完成 | `skills/MCM-01…MCM-12`、`docs/SKILLS.md` |
| 4 统一 Python 工具链 | 完成 | `src/mcm2/`、`docs/TOOLCHAIN.md`、CLI 冒烟 |
| 5 绘图/写作标准与模板 | 完成 | `docs/standards/`、`templates/figures/gallery/`、`templates/paper/` |
| 6 模型选择/验证/多智能体 | 完成 | `docs/MODEL_SELECTION.md`、`docs/MULTI_AGENT_WORKFLOW.md`、`agents/` |
| 7 E-2026-CWS 压力测试 | 完成（有 NOT_RUN 项） | `stress/E-2026-CWS/`、`docs/STRESS_TEST_REPORT.md`、`qa/qa_report.json` |
| 8 旧 Skills 清理 | 完成 | `docs/MIGRATION_AND_RETIREMENT.md`、`history/legacy-skills-20261227.tar.gz` |
| 9 测试/版本/维护 | 完成（pytest 未运行） | `docs/TEST_REPORT.md`、`CHANGELOG.md`、`docs/MAINTENANCE_PLAN.md` |
| 10 生产化与 MCP 部署 | 完成 | `src/mcm2/mcp_server.py`、`catalog/`、`scripts/deploy_local.sh`、`docs/DEPLOYMENT.md`、OpenClaw MCP `mcm2` 已注册 |

## 当前数字锚点（E-2026-CWS）

- 数据：真实 210,384 行；填 8.064%；留出 52,560 行；仿真 210,384 行。
- 模型：MLP(state7)，留出 R² 0.6883；对题面给上界效率 1.0148（CI 0.984–1.045）；严格自算上界效率 0.9997。
- 验证：共形 0.883（全局）/0.902（分组）；总量相对 RMSE 48.22%；负预测 15.4%（softplus 0%）。
- 预算：δ=0.0027 < 散布 0.0117；ρ*=1.005；结论：买仿真能力 + 保留真实观测做验证。
- 论文：`stress/E-2026-CWS/paper/main.pdf` 15 页；QA PASS（tex audit CONDITIONAL_PASS）。

## 遗留与下一步

- [ ] 用户运行 `pytest tests/ -q` 并回填结果（`docs/TEST_REPORT.md`）。
- [ ] 空间统计（变差函数/克里金）在 ≥ 4×4 网格上再验证。
- [ ] 多年留出（需更多年份数据）。
- [ ] 可选：安装 `shap`、`cvxpy`、`ortools` 并补相应示例（非阻塞）。
- [ ] 可选：英文版 E-2026-CWS 论文（当前中文版；模板 `templates/paper/mcm-en` 可编译）。
- [ ] 将 `stress/E-2026-CWS/paper/main.pdf` 与报告登记 Mac 同步（`deliver-report.sh`，如需）。
