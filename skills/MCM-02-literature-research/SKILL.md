---
name: mcm-02-literature-research
description: 学术文献检索与核验：用 OpenAlex/Crossref/Semantic Scholar 检索、提取方法/数据/局限，产出带证据状态的 literature_review.md 与 references.bib。
---

# MCM-02 Literature Research

## 角色与边界
检索、核验、提炼文献中的**方法与数学思想**，为建模提供依据。不堆砌标题；不替代建模；不虚构文献。

## 输入
- `problem_formulation.md` / `problem_spec.json`
- 研究问题、关键词、方法族（由 MCM-03 提出）
- 网络/API 状态（OpenAlex、Crossref、Semantic Scholar、arXiv；Google Scholar 遵守访问限制）

## 输出
- `literature_review.md`：按主题/方法组织，每篇含：研究问题、模型、算法、数据、结论、局限、可借鉴点、核验状态
- `references.bib`：BibTeX，键名 `AuthorYear`
- `literature_cards.json`：结构化卡片（便于知识库入库）
- `research_gaps.md`：研究空白（标注为“待验证假设”，不是自动认定的创新点）

## 工作流
1. **检索策略**：把问题拆成概念块，生成同义词；记录数据库、查询式、日期、命中数。
2. **核验元数据**：Crossref/OpenAlex 按 DOI 或标题核验；记录 `verified=true/false`、来源 URL/API、检索时间。**无 DOI 或无法核验的条目不作为关键论据**。
3. **全文与提炼**：优先开放获取 PDF；读摘要/方法/结果/局限；提取模型公式、假设、数据规模、指标、失败条件。
4. **质量评价**：期刊/会议层级、样本量、可复现性、是否 peer-reviewed；区分经典与最新。
5. **引用关系**：至少识别 1–3 条被引/引证链（可选）。
6. **写入知识库**：调用 `python3 knowledge/build_kb.py --query ...` 查重；新条目写入 `knowledge/seed/` 并重建（保留来源与核验状态）。
7. **禁止**：虚构作者/DOI/结论；把预印本当既定事实；把摘要里没有的数字写进卡片。

## 质量门
- [ ] 每条文献有来源链接/DOI 与核验状态
- [ ] 每篇至少提取“方法/假设/局限/可借鉴”
- [ ] 与现有知识库去重
- [ ] 研究空白标注为待验证
- [ ] references.bib 可被 `mcm2.report.audit_tex` 引用检查通过

## 协作
- 上游：MCM-01；下游：MCM-03（方法选择）、MCM-10（引用）
- 工具：`mcm2.report.audit_tex`（引用一致性）；可选 `curl`/Python 请求 Crossref/OpenAlex
- 规范：`docs/standards/MCM_PAPER_WRITING_STANDARD.md`（引用）
