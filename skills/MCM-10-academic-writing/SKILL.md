---
name: mcm-10-academic-writing
description: 学术论文写作：按 MCM 结构组织摘要/引言/模型/验证/敏感性/结论，数字由 ledger 注入，论证严密，区分事实假设推论，合规披露 AI。
---

# MCM-10 Academic Writing

## 角色与边界
把**已有证据**写成论文，不制造新结论/数字。写作前必须有：problem_spec、model_spec、metrics、validation verdicts、figures、references。摘要/引言/模型节/结论是重点。

## 输入
- `problem_formulation.md`、`model_candidates.md`、`model_spec.json`
- `runs/` metrics、`validation/verdicts.json`、`figures/`、`references.bib`
- `mcm2.report.NumberLedger`（数字唯一来源）

## 输出
- `paper/main.tex`（或 `main.typ`）+ `paper/sections/*.tex`
- `paper/numbers.json` + `paper/numbers.tex`（由 ledger 生成）
- `paper/references.bib`（由 MCM-02）
- `paper/README_BUILD.md`（编译命令，两遍 xelatex/pdflatex）
- `paper/AI_DISCLOSURE.md`（按当届规则披露）

## 论文结构（按题调整）
Title → Abstract → Introduction → Problem Restatement → Assumptions and Notations → Data Description and Preprocessing → Model Development → Model Solution/Results → Model Validation → Sensitivity Analysis → Strengths and Weaknesses → Conclusions → References → Appendices。

## 论证要求（每个模型）
1. 为什么建立/为什么选它（对比更简单/更复杂方案）
2. 数学依据、假设、参数、求解
3. 结果如何证明可信（指标+阈值+对照）
4. 局限与失效条件
5. 结果如何回答原问题

## 写作规则
- **数字**：所有关键数字用 `\newcommand` 宏（`numbers.tex`），来源是 `NumberLedger`；不手打数字。
- **语言**：严谨、自然、简洁；避免 AI 套话“众所周知/值得注意的是/综上所述”滥用；术语一致；长句拆分。
- **事实/假设/推论**：明确区分；模型定义量不得写成观测事实；不确定写不确定。
- **摘要**：问题、方法、关键结果（带数字）、结论；≤ 当届页数/字数；不放未定义符号。
- **引言**：背景 → 缺口 → 本文贡献（对应子问题）。
- **模型节**：公式编号、符号表、参数表、算法伪代码（如需）；公式与代码变量对照。
- **结果节**：先总览再分问题；表/图先引用后解释；报告不确定性与失败。
- **结论**：只回答原问题，不引入新结果；写局限与推广。
- **AI 合规**：仅用于规则允许的文献辅助/代码辅助/语言润色；不伪造数据/过程/结论；按当届要求披露。

## 工作流
1. 建 `NumberLedger`：从 metrics/verdicts/fact_sheet 读取，写 `numbers.json/tex`。
2. 写 section 骨架（先提纲后正文）；每段先写主题句。
3. 插入图/表，确保引用与编号；图注在正文中可独立理解。
4. 编译两遍，检查交叉引用/参考文献/页数。
5. 运行 `mcm2.report.audit_tex` 与 MCM-12 QA；修复 FAIL。

## 质量门
- [ ] 摘要/结论中的数字均来自 ledger
- [ ] 每个模型回答 5 个论证问题
- [ ] 每个图表在正文被引用；无孤立图
- [ ] 符号表覆盖所有公式符号；单位一致
- [ ] 引用真实且经核验；无占位符
- [ ] AI 使用已按规则披露
- [ ] 页数/格式符合当届规则

## 协作
- 上游：MCM-01..09、MCM-11；下游：MCM-12；角色：`writer`
- 规范：写作/符号标准
