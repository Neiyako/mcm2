---
name: mcm-12-paper-qa
description: 论文最终质量控制：检查公式/符号/导数/代码公式一致/图表一致/数据来源/引用真实/结论支持/逻辑跳跃/过度声称/提交规范，产出 qa_report.json。
---

# MCM-12 Paper Quality Assurance

## 角色与边界
最终独立审查，按“可提交/需修复/拒收”判定；不替作者改结论，不放过失败/未运行项，不接受“基本一致”式模糊。

## 输入
- `paper/` 源文件与 PDF
- `problem_spec.json`、`model_spec.json`、`runs/`、`validation/verdicts.json`、`numbers.json`
- `references.bib`、当届竞赛规则（页数/匿名/AI 披露/文件格式）

## 输出
- `qa/qa_report.json`：逐项 `PASS|FAIL|CONDITIONAL_PASS|NOT_RUN` + 证据
- `qa/fix_list.md`：按严重程度排序的修复项
- `qa/submission_checklist.md`：文件名/页数/匿名/格式/编译通过

## 检查清单
**数学**
- [ ] 所有公式符号在符号表定义；单位/量纲一致
- [ ] 推导完整（关键步骤、适用条件、近似误差）
- [ ] 目标函数/约束/变量域正确
- [ ] 模型定义量 vs 观测事实不混淆

**代码-论文一致**
- [ ] 公式 ↔ 代码变量对照表齐全
- [ ] 论文数字全部来自 `numbers.tex`/`NumberLedger`，与 `metrics.json` 一致
- [ ] 伪代码/算法与实现一致（步骤/停止条件）

**图表**
- [ ] 每图有论证用途、正文引用、编号/标签/单位/图例
- [ ] 图可代码重生成；manifest 完整
- [ ] 图像分辨率/灰度可辨/不截断误导

**数据与文献**
- [ ] 数据来源/版本/预处理可追溯
- [ ] 引用真实、DOI/URL 可核验；无虚构文献
- [ ] `references.bib` 键与正文一致

**结论**
- [ ] 每个结论有实验/数据支持；无逻辑跳跃
- [ ] 无过度声称（“证明/最优/必然”检查）
- [ ] 失败/局限/不确定性如实写明
- [ ] 摘要/结论数字与正文一致

**合规**
- [ ] 页数/匿名/字体/文件命名符合当届规则
- [ ] AI 使用披露符合规则
- [ ] 无占位符/TODO；无内部文件路径/隐私泄露
- [ ] 编译成功（两遍），PDF 可打开

## 工作流
1. 运行 `python3 -m mcm2.cli paper-audit paper/main.tex --ledger paper/numbers.json --bib paper/references.bib --out qa/tex_audit.json`。
2. 逐条执行清单；抽取至少 5 个关键数字，从 `metrics.json` 独立重算。
3. 把 `validation/verdicts.json` 与论文表述对照；把 FAIL/NOT_RUN 核对是否披露。
4. 输出 `qa_report.json` 与 `fix_list.md`；FAIL 项必须修复或明确告知。
5. 复检；全部 PASS/CONDITIONAL 后才建议提交。

## 判定
- `PASS`：全部检查通过。
- `CONDITIONAL_PASS`：仅剩不影响结论的排版/可读性小问题。
- `FAIL`：公式/数字/引用/逻辑/合规任一严重问题。
- `NOT_RUN`：未检查项（不得当作通过）。

## 协作
- 上游：MCM-10 及所有阶段；角色：`reviewer` + `lead`（最终验收）
- 与 MCM-07 独立：07 管模型可信，12 管论文成稿质量
