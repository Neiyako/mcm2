# MCM Paper Writing Standard v2.0

> 面向 MCM/ICM 与国内数模竞赛的通用写作规范。竞赛细则（页数、AI 披露、摘要格式）以**当届官方规则**为准。

## 1. 结构（按题目调整，不机械套用）

1. Title
2. Abstract（问题、方法、关键结果数字、结论）
3. Introduction（背景、问题、贡献）
4. Problem Restatement
5. Assumptions and Notations
6. Data Description and Preprocessing
7. Model Development（每个模型：为什么、假设、公式、参数、求解）
8. Model Solution / Results
9. Model Validation（独立验证、误差、共线性/残差/敏感性/不确定性）
10. Sensitivity Analysis
11. Strengths and Weaknesses
12. Conclusions（回答原问题，不引入新结论）
13. References（可核验、格式统一）
14. Appendices（代码、补充表、复现说明）

## 2. 论证模板（每个模型必须回答）

- 为什么建立这个模型？为什么选它而不是更简单/更复杂的？
- 数学依据、假设、参数如何确定、如何求解？
- 如何证明结果可信（验证指标、阈值、对照）？
- 局限是什么？结果如何回答原始问题？

## 3. 语言

- 严谨、自然、准确；避免空泛高级词、机械 AI 套话、夸大结论。
- 区分事实/假设/推论；用证据说话；每个关键数字给出来源（表/图/代码/文献）。
- 数学术语全文一致；长句拆短；避免重复。
- 英文稿避免中式英语；中文稿术语首次给英文原文。
- AI 使用只在规则允许范围内，并按当届要求披露。

## 4. 证据与引用

- 参考文献必须真实可核验；每条含作者、标题、年份、期刊/会议、DOI/URL；未核实标 `[unverified]` 且不作为关键论据。
- 图表必须在正文被引用；图注说明变量、单位、数据范围。
- 所有数字来自 `NumberLedger`（`mcm2.report`），论文正文不手打数字。
- 摘要中的数字必须是最终结果，不是占位符。

## 5. 提交前 QA

- `mcm2.report.audit_tex` 无 FAIL；`6verity` 等价检查（章节/图/引用/占位符）通过。
- 页数、字体、匿名要求符合当届规则；附录代码可复现。
- 失败/未运行项如实标注，不用“效果良好”模糊化。
