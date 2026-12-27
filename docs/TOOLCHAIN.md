# MCM 2.0 Python 工具链参考

安装：

```bash
cd /home/ayaka/projects/mcm-2.0
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -e . --no-deps
.venv/bin/python -m mcm2.cli version   # mcm2 2.0.0
```

## 模块速查

| 模块 | 关键函数 | 用途 |
|---|---|---|
| `mcm2.core` | `set_seed`, `Experiment`, `environment_snapshot` | 随机种子、运行 manifest、环境快照 |
| `mcm2.data` | `audit_dataframe`, `detect_fill_values`, `thermodynamic_consistency`, `time_split_masks`, `block_bootstrap_indices` | 数据审计、物理一致性、切分、块 bootstrap |
| `mcm2.stats` | `descriptive_table`, `correlation_matrix`, `hypothesis_tests`, `bootstrap_statistic`, `bootstrap_metric_ci`, `regression_diagnostics` | 统计摘要/检验/区间/诊断 |
| `mcm2.models` | `fit_model`, `regression_metrics`, `model_comparison_table`, `selection_score`, `efficiency` | 模型动物园、指标、比较与效率 |
| `mcm2.validation` | `blocked_time_folds`, `blocked_cv`, `split_conformal_intervals`, `conformal_report`, `group_conformal_quantiles`, `residual_stratification`, `ablation_study`, `one_at_a_time_sensitivity`, `three_state_verdict` | 验证全套 |
| `mcm2.optimization` | `solve_lp`, `solve_milp`, `assignment_problem`, `knapsack_dp`, `pareto_front`, `network_min_cost_flow` | LP/MILP/分配/多目标/网络流 |
| `mcm2.algorithms` | `genetic_algorithm`, `particle_swarm`, `simulated_annealing`, `bayesian_optimization`, `monte_carlo_integrate`, `numerical_integral`, `numerical_derivative`, `greedy_set_cover`, `parallel_map` | 元启发式/数值/蒙特卡洛 |
| `mcm2.applied` | `solve_ode`, `fit_ode_parameters`, `entropy_weights`, `topsis`, `ahp_weights`, `queueing_mm1`, `markov_stationary`, `zero_sum_game_value`, `idw_interpolate`, `conjugate_normal_update` | 应用模型族 |
| `mcm2.plotting` | `set_style`, `save_figure`, 16 个绘图模板 | 期刊级绘图 |
| `mcm2.report` | `NumberLedger`, `audit_tex`, `markdown_table` | 数字宏与论文审计 |
| `mcm2.workflow` | `ROLES`, `TASKS`, `validate_dag`, `parallel_layers`, `to_json` | 多智能体 DAG |

## CLI

```bash
.venv/bin/python -m mcm2.cli version
.venv/bin/python -m mcm2.cli audit-csv data.csv --out audit.json
.venv/bin/python -m mcm2.cli workflow --out agents/workflow.json
.venv/bin/python -m mcm2.cli plot-gallery --out templates/figures/gallery
.venv/bin/python -m mcm2.cli paper-audit paper/main.tex --ledger paper/numbers.json --bib paper/references.bib
```

## 缺失可选依赖与策略

- `cvxpy` / `pulp` / `pyomo` / `ortools`：未安装；LP/MILP 用 SciPy HiGHS 已覆盖基础需求；需要时再安装并记录版本。
- `shap`：未安装；特征重要性用树模型 `feature_importances_` 与消融替代；需要时安装。
- `PyMC`/`ArviZ`：未安装；贝叶斯仅提供共轭更新示例，完整 MCMC 属后续。
- 不盲目安装大包；安装前评估依赖体积与维护成本，并写入 manifest。
