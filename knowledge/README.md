# MCM 2.0 知识库

SQLite + FTS5，构建脚本 `build_kb.py`，条目源在 `seed/`，可读索引 `INDEX.md`。

## 条目统计（2026-12-27）

| 类型 | 数量 | 说明 |
|---|---:|---|
| foundation | 12 | 高数、线代、概率统计、ODE/PDE、数值分析、离散、运筹、图论、随机过程、优化、动力系统、数值计算 |
| model | 18 | 回归、时间序列、微分方程、动力系统、评价决策、多目标优化、组合优化、网络、博弈、排队、随机模拟、蒙特卡洛、统计推断、贝叶斯、空间统计、时空、ML 与 DL、物理信息建模 |
| algorithm | 16 | LP/MILP/凸/非线性、GA/PSO/SA/贝叶斯优化、DP、启发式、蒙特卡洛、数值积分/微分、矩阵/稀疏/并行 |
| paper | 16 | 全部经 Crossref DOI 核验（`seed/references_verified.json`） |
| dataset | 4 | E-2026-CWS、NCEP R1、ERA5、TUM RGB-D |
| failure | 9 | 来自 E-2026-CWS 与科研实践的真实失败模式 |

每个 model 条目包含要求的 14 字段：数学原理、适用条件、假设、表达式、参数、估计、求解、Python、MATLAB、优缺点、失效条件、案例、验证、扩展。
`build_kb.py` 会检查字段缺失并失败；`status` 区分 `implemented` / `documented` / `scaffold`，不把未实现写成已实现。

## 查询

```bash
python3 knowledge/build_kb.py --query 共形
python3 knowledge/build_kb.py --query leakage
sqlite3 knowledge/mcm_knowledge.db "select kind,count(*) from entries group by kind;"
```

检索对 Latin 用 FTS5，对中文/子串用 LIKE 回退；结果限制条数，避免上下文膨胀。

## 文献核验

`seed/references_verified.json` 由 Crossref API 逐条核验（含 `verified`、标题、作者、年份、DOI）。
未核验文献不得标 `verified`；论文引用只用 `references.bib` 中已核验条目。

## 更新流程

1. 修改/新增 `seed/content_core.py` 或 `content_models.py`（或 `references_verified.json`）。
2. 运行 `python3 knowledge/build_kb.py`；要求 `missing_model_fields: []`。
3. 检查 `INDEX.md` 与 `mcm_knowledge.db`；提交 Git 并写 CHANGELOG。
