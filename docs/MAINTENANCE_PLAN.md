# 长期维护与迭代计划（J）

## 1. 版本与变更

- 语义版本：`2.0.x` 基础设施；知识库/技能单次大改升 minor。
- 每次变更写 `CHANGELOG.md`：Added/Changed/Fixed/Retired/Test status（未运行测试必须标注 NOT_RUN）。
- Git：`main` 为稳定；功能分支 `feat/...`；合并前由用户运行测试并记录结果。
- 退役资产：先备份 tar + SHA-256，再删；保留回滚说明。

## 2. 定期检查（建议）

| 周期 | 任务 | 命令/位置 |
|---|---|---|
| 每周 | 检查依赖版本与安全更新；评估是否引入新包 | `pip list --outdated`（用户执行）；不盲目升级 |
| 每月 | 更新文献：检索新方法/经典复现，核验 DOI 后入库 | `knowledge/seed/references_verified.json` + `build_kb.py` |
| 每月 | 运行 `stress/E-2026-CWS/run_all.sh` 回归（或按季） | 生成新数字/图，检查 QA |
| 每季 | 审视 Skills 质量门与模板；收集失败案例 | `knowledge/seed/content_core.py` FAILURES |
| 每季 | 清理过期/重复知识条目；做记忆体检 | `knowledge/INDEX.md` |
| 每年 | 核对竞赛规则（页数/AI 披露/匿名） | 以 COMAP/国赛官网为准，更新写作标准 |

## 3. 维护清单

1. **依赖**：固定关键包版本；新增依赖前评估体积/维护成本；缺失可选包（cvxpy/pulp/shap）按需安装并记录。
2. **知识库**：所有新条目须带来源/核验状态；不把未验证内容写成 `verified`；模型 14 字段缺一不可（`build_kb.py` 会报错）。
3. **绘图**：任何新模板须进 `mcm2.plotting` 并加入 `plot-gallery`；保持灰度可辨与 300 dpi/PDF。
4. **论文**：所有数字经 `NumberLedger`；`audit_tex` 无 FAIL；保持 `numbers.json` 的来源字段。
5. **实验**：用 `Experiment` 记录 manifest；失败也保留；未执行写 `NOT_RUN`。
6. **技能**：12 个 SKILL 的契约变更需同步 `docs/SKILLS.md` 与 OpenClaw workspace 副本。
7. **多智能体**：角色/任务 DAG 改动需 `validate_dag` 通过；新增角色须明确不做什么。
8. **安全**：不把密钥/私有数据写入 Git/reports；`history/` 仅本地。

## 4. 迭代建议（按优先级）

- **P1**：补 `shap` 或排列重要性对照；为树模型/MLP 增加 seed 稳定性实验（3–5 seeds）。
- **P1**：为 `mcm2.plotting` 增加中文字体自动检测与拉丁/中文混排验证；增加双栏宽度辅助函数。
- **P2**：实现归一化共形（normalized residuals）与 CV+ 共形，对照分组共形。
- **P2**：增加 `cvxpy`/`ortools` 可选后端；LP/MILP 实现多目标 ε-约束示例。
- **P2**：把 `run_all.sh` 的论文编译纳入 `make`；增加输出 SHA-256 汇总 `SUMS`。
- **P3**：增加空间统计模块（变差函数/克里金）用于非退化网格。
- **P3**：构建英文模板的完整示例论文（编译验证）；补充 `AI_DISCLOSURE` 模板。

## 5. 维护触发条件

- 依赖升级导致脚本失败 → 记录版本、回滚或修复；不得静默删功能。
- 知识冲突 → 依“当前用户指令 > 现场观察 > 新记忆 > 旧记忆”裁决，并写冲突记录。
- 旧技能/旧路径再次出现 → 检查注册表与记忆协议，防止并行运行。
- 论文/图表数字不一致 → 以 `numbers.json` 与源输出为准，重跑 09/10。
