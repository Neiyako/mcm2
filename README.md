# MCM 2.0 — 数学建模科研能力体系

MCM 2.0 是对旧 MCM Skills 体系的整体重构：保留历史知识、论文、代码与有效经验，
废弃旧技能架构，建立一套可验证、可复现、可迁移的数学建模科研基础设施。

## 目录

| 路径 | 内容 |
|---|---|
| `docs/` | 资产审计、架构、标准、压力测试、迁移与维护文档 |
| `docs/standards/` | 六项全局标准（编码/绘图/数学符号/写作/实验/复现） |
| `knowledge/` | 结构化知识库（SQLite + 可读条目 + 构建脚本） |
| `skills/` | 新 MCM Skills（MCM-01 … MCM-12） |
| `src/mcm2/` | 统一 Python 科研工具链 |
| `templates/` | 学术绘图模板与论文模板 |
| `stress/E-2026-CWS/` | E-2026-CWS 压力测试（数据、脚本、图、论文、报告） |
| `agents/` | 多智能体角色与工作流契约 |
| `catalog/` | Skills + MCP tools 收录列表（`CATALOG.md`、`skills.json`、`mcp-tools.json`） |
| `scripts/` | 安装、部署、MCP 注册、目录生成、健康检查 |
| `deploy/` | OpenClaw MCP 配置示例 |
| `history/` | 历史归档解压副本（不纳入 Git）与旧技能备份 |

## 快速开始

```bash
cd /home/ayaka/projects/mcm-2.0
python3 -m venv --system-site-packages .venv   # PEP 668: 使用项目 venv，复用系统科学计算包
.venv/bin/pip install -e . --no-deps
.venv/bin/python knowledge/build_kb.py         # 构建知识库
.venv/bin/python -m mcm2.cli --help            # 工具链入口
bash stress/E-2026-CWS/run_all.sh              # 复现压力测试（约数分钟）
```

## MCP 服务与一键部署

```bash
bash scripts/deploy_local.sh     # venv + 包 + 目录 + Skills + MCP 注册 + healthcheck
openclaw mcp show mcm2
openclaw mcp probe mcm2
```

- MCP server：`python -m mcm2.mcp_server`（stdio，10 个工具：知识库检索、数据审计、回归拟合、共形、论文审计、工作流等）。
- 文件访问受 `MCM2_ALLOWED_ROOTS` 限制；服务不写文件、不联网、无 shell。
- 收录列表：`catalog/CATALOG.md`；部署细节与排障见 `docs/DEPLOYMENT.md`。
- 安全策略见 `SECURITY.md`。

## 原则

1. 不编造论文、数据、DOI、实验结论。
2. 先建立数学/统计基线，再逐级增加模型复杂度。
3. 所有数字可追溯到 `results/` 的机器产物；论文数字由脚本注入。
4. 未执行记为 `NOT_RUN`，不等于通过。
5. 旧体系在完成迁移与验收后退役，备份保留在 `history/legacy-skills-20261227.tar.gz`。
