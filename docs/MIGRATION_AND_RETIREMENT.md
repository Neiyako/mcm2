# 旧 Skills 迁移与退役报告（I）

> 执行日期：2026-12-27 · 范围：`/home/ayaka/.ayaka/skills-library` 中 9 个旧 MCM 技能及其 archive/variants 副本
> 备份：`/home/ayaka/projects/mcm-2.0/history/legacy-skills-20261227.tar.gz`

## 1. 执行顺序

1. 全面盘点（`docs/AUDIT.md`、`history/asset_inventory.json`、`history/ARCHIVE_SHA256SUMS.txt`）。
2. 提取有效知识到 `knowledge/` 与 `docs/standards/`（12 基础、18 模型、16 算法、16 核验文献、9 失败案例）。
3. 重写 12 个新 Skills（`skills/MCM-01…MCM-12`）。
4. 完成依赖检查：新 Skills 不 import/不调用旧技能路径；新工具链不依赖旧目录。
5. 完成 E-2026-CWS 压力测试（`stress/E-2026-CWS/`，QA PASS）。
6. 备份旧资产（45 个目录、2520 个文件），校验 tar 完整性。
7. 删除旧目录（`agent-skills`、`agent-skills-archive`、`agent-skills-archive/.variants/*` 下 9 个名字的所有副本）。
8. 清理注册表与清单引用。
9. 安装新 Skills 到 OpenClaw workspace 并验证加载。
10. 更新记忆协议中的旧技能段落。

## 2. 备份证据

- 归档：`history/legacy-skills-20261227.tar.gz`
- SHA-256：`6589b679801200ba878334c4dcb955acd3318e95765b5e4e36ad9ecabb2011b8`
- 节数/文件：45 个目录，2520 个文件；`tar -tzf` 完整性检查通过。
- 原始 9 个活动目录规模：418 个文件、约 12.1 MB；archive/variants 共 45 个目录（含 3 组历史变体）。

## 3. 删除与注册表变化

| 项 | 删除前 | 删除后 | 说明 |
|---|---:|---:|---|
| 旧 MCM 技能目录（活动） | 9 | 0 | `find` 核查无残留 |
| 旧 MCM 技能目录（archive/variants） | 36 | 0 | 45 全部在备份中 |
| `.ayaka/registry/skills.json` 条目 | 311 | 305 | 删 18 条（9 + `agent-` 前缀重复），新增 12 条 `mcm-01..12` |
| `skills-library-manifest.json` 条目 | 293 | 275 | 过滤旧条目；`total_registry` 更新为 305 |
| `skills-registry.md` | 旧版 | 重新生成 | 305 条，顶部注明旧技能退役 |
| `memory/hippo/protocols/skills-registry.md` | 旧 MCM 段 | 已替换 | 指向新路径与备份 |

备份文件：
- `~/.ayaka/registry/skills.json.bak-20261227-222402`
- `~/.ayaka/registry/skills-library-manifest.json.bak-20261227-222402`

## 4. 新 Skills 安装与加载

- 源目录：`/home/ayaka/projects/mcm-2.0/skills/MCM-XX-*`
- 安装目录：`/home/ayaka/.openclaw/workspace/skills/mcm/mcm-XX-*`（12 个，目录名与 frontmatter `name` 对齐）
- 验证：`openclaw skills list` 显示 12 条 `✓ ready`（来源 `openclaw-workspace`）：
  `mcm-01-problem-analysis` … `mcm-12-paper-qa`。

## 5. 知识迁移映射（旧 → 新）

| 旧资产 | 迁移内容 | 新位置 |
|---|---|---|
| `1start/2analysis` | 四天工作流、假设预检、子问题拆解 | `skills/MCM-01/03`、`docs/standards/` |
| `3coding-visual` | 可复现代码、图模板思想 | `MCM-05/08/09`、`mcm2.models/plotting` |
| `4drawio` | 框架/流程/结构图 | `mcm2.plotting.plot_framework/pipeline/flowchart/model_structure` |
| `5writing` | 章节结构、模板族、图注规范 | `templates/paper/`、`MCM-10`、写作标准 |
| `6verity` | 提交检查、占位符/数字一致性 | `MCM-12`、`mcm2.report.audit_tex`、`10_qa.py` |
| `_references` | 建模规范/美赛写作要点 | 六项标准文档（重写，不复制过期内容） |
| `doctor` | 环境自检思想 | `mcm2.core.environment_snapshot`、`Experiment` manifest |
| `mathmodel-figure-templates` | 绘图类型索引 | `mcm2.plotting` 18 模板（重写，不沿用默认样式） |
| MCMtools | 结果原子/宏/审计/101 模板分类 | `NumberLedger`、`audit_tex`、模板目录与知识库 |
| E-2026-CWS | 数据/题面/方法/参考对照 | `stress/E-2026-CWS/`（重跑，不复制结论） |

## 6. 回滚方法

```bash
# 1) 恢复旧技能目录
cd /home/ayaka/.ayaka/skills-library && tar -xzf /home/ayaka/projects/mcm-2.0/history/legacy-skills-20261227.tar.gz
# 2) 恢复注册表与清单
cp /home/ayaka/.ayaka/registry/skills.json.bak-20261227-222402 /home/ayaka/.ayaka/registry/skills.json
cp /home/ayaka/.ayaka/registry/skills-library-manifest.json.bak-20261227-222402 /home/ayaka/.ayaka/registry/skills-library-manifest.json
# 3) 如需撤销新技能
rm -rf /home/ayaka/.openclaw/workspace/skills/mcm
# 4) 新建会话或重启 gateway 使技能列表刷新
```

> 旧技能仅用于回滚，不作为 2.0 的运行依赖；旧目录已删除，不保留旧版与新版并行运行。

## 7. 未清理/保留项（有意）

- `history/extracted/`：E-2026-CWS 与 MCMtools 归档解压副本（只读参考，不进 Git）。
- `knowledge/seed/references_verified.json`：核验过的文献元数据（保留来源）。
- `~/.ayaka/skills-library/agent-skills-archive/nature-*`：通用科研写作/文献技能，不属于旧 MCM 体系，保留。
- `MCMtools` 归档本体仍在云盘（`file-639af2323e864269`）；未删除，作为历史版本备份。
