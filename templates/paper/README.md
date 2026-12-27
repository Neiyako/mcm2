# 论文模板库

MCM 2.0 写作规范见 `docs/standards/MCM_PAPER_WRITING_STANDARD.md`；本目录提供可直接编译的骨架。

## 目录

- `mcm-en/`：英文 MCM/ICM 体例（Summary Sheet + 14 节骨架，article 文档类）。
- `mcm-zh/`：中文训练/国赛体例（ctexart，结构同 MCM 2.0 规范）。
- 完整范例：`stress/E-2026-CWS/paper/`（15 页，15 张图/多张表，`numbers.tex` 由 `mcm2.report.NumberLedger` 生成）。

## 编译

```bash
cd mcm-en   # 或 mcm-zh
xelatex main.tex && xelatex main.tex   # 含引用时先 bibtex main
```

## 使用规则

1. 先用 `python3 -m mcm2.cli paper-audit main.tex --ledger numbers.json --bib references.bib` 检查占位符/图路径/引用。
2. 关键数字一律写入 `NumberLedger`，由 `numbers.tex` 注入；不要手打数字。
3. 图表必须在正文引用；图注包含变量、单位、数据范围。
4. 结构可按题目调整，但 Abstract / Introduction / Model Development / Validation / Conclusions 必须存在。
5. AI 使用按当届竞赛规则披露；不伪造数据、文献或结论。
