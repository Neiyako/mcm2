# MCM 2.0 部署与 MCP 配置

> 适用：本机 garbage-king（Linux）与任意 Linux/macOS 开发机；MCP 使用 stdio 传输，不监听端口。

## 1. 前置

- Python ≥ 3.11；建议 `python3 -m venv --system-site-packages .venv` 复用系统科学计算包。
- 可选：`openclaw` CLI（自动注册 MCP 与技能）；否则使用任意 MCP 客户端按 `deploy/openclaw-mcp.json` 配置。
- 不把真实数据、密钥放入仓库；`history/`、`stress/**/data/*.csv`、`outputs/runs/` 已 gitignore。

## 2. 一键本地部署

```bash
cd /home/ayaka/projects/mcm-2.0
bash scripts/deploy_local.sh
```

脚本执行：
1. 创建 `.venv`（若不存在）；`pip install -e '.[mcp]'`；
2. 生成 `catalog/skills.json`、`catalog/mcp-tools.json`、`catalog/CATALOG.md`；
3. 安装 12 个 Skills 到 `~/.openclaw/workspace/skills/mcm/`；
4. 注册 MCP server `mcm2` 到 OpenClaw（若 CLI 存在）；
5. 运行 `scripts/healthcheck.py`，要求 `status: PASS`。

## 3. MCP 服务

- 入口：`python -m mcm2.mcp_server` 或 `.venv/bin/mcm2-mcp`。
- 传输：stdio；工具 10 个：
  `mcm2_info`、`mcm2_kb_search`、`mcm2_skills_catalog`、`mcm2_audit_csv`、`mcm2_workflow_plan`、
  `mcm2_fit_regression`、`mcm2_conformal`、`mcm2_paper_audit`、`mcm2_plot_templates`、`mcm2_environment`。
- 文件访问：仅允许 `MCM2_ALLOWED_ROOTS`（默认 cwd、仓库根、`~/.openclaw/workspace`）；服务不写文件、不联网、无 shell。
- 版本锁定：`mcp>=2.0,<3`；`MCPServer` API（mcp 2.x，原 FastMCP 重命名）。

### OpenClaw 手动注册

```bash
openclaw mcp set mcm2 '{"command":"/home/ayaka/projects/mcm-2.0/.venv/bin/python","args":["-m","mcm2.mcp_server"],"cwd":"/home/ayaka/projects/mcm-2.0","env":{"MCM2_ALLOWED_ROOTS":"/home/ayaka/projects/mcm-2.0:/home/ayaka/.openclaw/workspace"},"timeout":30}'
openclaw mcp list
openclaw mcp probe mcm2
```

注册后新会话/下一轮生效；必要时 `openclaw mcp reload`。

### 其他 MCP 客户端

复制 `deploy/openclaw-mcp.json` 的 JSON 对象到客户端的 `mcpServers`（名称 `mcm2`）。

## 4. Skills 安装

- 源：`skills/MCM-01…MCM-12`
- 目标：`~/.openclaw/workspace/skills/mcm/mcm-01-…mcm-12-…`（目录名 = frontmatter `name`）
- 验证：`openclaw skills list | grep mcm` 应显示 12 条 `ready`。
- 脚本：`python scripts/install_skills.py [--target ...] [--dry-run]`。

## 5. 验证与排障

```bash
.venv/bin/python scripts/healthcheck.py
openclaw mcp show mcm2
openclaw mcp probe mcm2
.venv/bin/python -m mcm2.cli version
```

- `ModuleNotFoundError: mcp`：`.venv/bin/pip install -e '.[mcp]'`。
- `mcp` 2.x 找不到 `FastMCP`：本项目使用 `mcp.server.mcpserver.MCPServer`，不要降级到 v1 的示例。
- 工具报 `path outside allowed roots`：把合法根加入 `MCM2_ALLOWED_ROOTS`（用冒号分隔），不要加 `/`。
- 工具列表为空：确认客户端使用 stdio 且命令为绝对路径；`openclaw mcp probe mcm2 --json` 查看错误。

## 6. 更新与回滚

- 更新：`git pull` → `bash scripts/deploy_local.sh` → 检查 healthcheck；Skills 与 MCP 会覆盖更新。
- 回滚 Skills：`tar -xzf history/legacy-skills-20261227.tar.gz`（旧体系）或 `git checkout <tag>` 重装。
- 回滚 MCP：`openclaw mcp unset mcm2`，然后重新注册旧配置。
- 公开仓库不含 `history/`、数据 CSV、运行产物；本地回滚备份保留在本机。

## 7. 生产检查清单

- [ ] `scripts/healthcheck.py` 输出 PASS
- [ ] `openclaw mcp probe mcm2` 列出 10 个工具
- [ ] `openclaw skills list` 显示 12 条 ready
- [ ] 仓库扫描无密钥/私有数据
- [ ] `pytest tests/ -q` 由用户执行并通过
- [ ] 更新 `CHANGELOG.md` 与 Git tag
