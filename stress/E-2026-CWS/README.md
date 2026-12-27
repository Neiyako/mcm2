# E-2026-CWS 区域云水资源压力测试

> MCM 2.0 第一号完整科研压力测试 · 2026-12-27

## 题目与数据

- 题面：`data/E-2026-CWS_题面.pdf`（原 `mcm_dataset/problem/E-2026-CWS_题面.tex`）
- 数据（只读副本，SHA-256 见 `data/MANIFEST_SHA256.json`）：
  - `observations_2019-2022.csv` 210,384 行
  - `observations_2023.csv` 52,560 行（留出年）
  - `simulation_2015-2018.csv` 210,384 行（历史仿真产品）
  - `station_register.csv`、`region_and_constants.csv`、`target_definition.md`、`数据说明.md`、`provenance.json`
- 来源：历史云盘归档 `file-b79ed85d12b54007`（`cwsim_mcm_20261109.tar`，146 MB），解压副本保留在项目 `history/extracted/`。

## 一键复现

```bash
cd /home/ayaka/projects/mcm-2.0/stress/E-2026-CWS
./run_all.sh
```

脚本顺序（每个脚本用 `mcm2.core.Experiment` 写 `runs/.../manifest.json`）：

| 脚本 | 任务 | 主要输出 |
|---|---|---|
| `01_data_audit.py` | 数据审计、填充值、热力学一致性 | `outputs/data_audit.json` |
| `02_simulator_audit.py` | 历史仿真器审计 + 块重采样重建对拍 | `outputs/simulator_audit.json`、`fidelity_by_variable.csv`、`acf_profile.csv` |
| `03_model_competition.py` | 3 特征集 × 多模型竞争（时间切分） | `outputs/model_competition.csv`、`best_model.json` |
| `04_validation.py` | 块 bootstrap、共形、误差分层、消融、总量误差传播 | `validation/*` |
| `05_region_totals.py` | 区域总量、季节、权重、留一站/层 | `outputs/region_totals.json` |
| `06_budget.py` | 固定规模五臂配比、δ/散布/ρ* | `outputs/budget_decision.json`、`mix_arms.csv` |
| `07_figures.py` | 14 组论文级图（PNG+PDF） | `figures/fig*.pdf` |
| `08_nonnegative_constraint.py` | 线性头 vs softplus 头代价 | `outputs/nonneg_constraint.json` |
| `09_make_numbers.py` | 数字账本与 LaTeX 宏 | `paper/numbers.json`、`numbers.tex` |
| `10_qa.py` | 论文静态审计、交付物检查 | `qa/qa_report.json` |

## 关键结果（本机重跑，可复核）

- 真实表零填充缺测 8.06%（16,966 行）；$q_c$ 在这些行均为 0，因此直接总量在保留/置零下相同（与参考答案“处理会改变总量”的表述有出入，本文如实记录并解释为模型抽样效应）。
- 仿真器：KS 最大为 RH 0.0595；$T$ 的 lag-8 ACF 真实 0.960 vs 仿真 0.737；判定 2 个 CONDITIONAL_PASS、4 个 PASS。
- 模型：MLP(state7) 验证 $R^2$ 0.6630、留出 $R^2$ 0.6883；对题面给上界 0.6783 的效率 1.0148（95% CI 0.984–1.045）；对严格自算上界 0.6885 的效率 0.9997。
- 负预测率 15.4%（线性头）；softplus 头将负值率降到 0，代价为 $R^2$ −0.0021。
- 总量：2023 年总量 $6.0367\times10^7$ m³，预测 $6.1011\times10^7$ m³（偏差 +1.07%），但逐时总量相对 RMSE 48.2%。
- 共形：全局覆盖 0.883，分组共形 0.902（名义 0.90）。
- 预算：$\delta=0.0027$ < 散布 0.0117；$\rho^\star=1.005$ < 1.20 → 买仿真能力，保留真实观测做验证/校准。

## 交付物

- 论文：`paper/main.pdf`（15 页，中文 MCM 体例；LaTeX 源码与 `numbers.tex` 同目录）
- QA：`qa/qa_summary.md`（PASS；tex audit CONDITIONAL_PASS，仅结构/未用宏警告）
- 复现清单：每个 `outputs/runs/<run>/manifest.json` 记录配置、种子、输入/输出 SHA-256、环境
- 机器可读结果：`outputs/`、`validation/`

## 已知边界（NOT_RUN / 限制）

- 3×3 网格下空间变差函数/邻域检验退化，空间验证记为 NOT_RUN；未声称空间结构正确。
- 留出年仅 2023 一年，未做多年重复。
- 目标量为模型定义量，压力约定 $p=10^4L$ 与物理压力差 100 倍（题面声明）。
- 仿真器重建与随附产品在 RH 上有差异（均值 47.2 vs 53.3），已记录原因；未追求逐位复刻。
- `pytest` 等质量门未由 AI 运行，由用户执行。
