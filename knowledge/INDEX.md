# MCM 2.0 知识库索引

生成时间：2026-12-27T22:00:00+08:00

## foundation (12)
- `found.calculus` 高等数学（微积分） — 极限、导数、积分、级数、多元微分与重积分，是连续建模与优化的一阶语言。
- `found.linear_algebra` 线性代数 — 向量空间、矩阵分解、特征值、最小二乘与条件数，是回归/降维/数值稳定性的根基。
- `found.probability` 概率论与数理统计 — 随机变量、分布、期望方差、大数定律与中心极限定理，是统计推断与不确定性的基础。
- `found.ode_pde` 常微分方程与偏微分方程 — 连续动力系统的建模语言：种群、传播、扩散、传热、波动与守恒律。
- `found.numerical_analysis` 数值分析 — 误差分析、插值、数值积分/微分、线性与非线性方程数值解、迭代收敛性。
- `found.discrete` 离散数学 — 集合、关系、组合计数、图论基础、逻辑与证明，是离散建模与算法正确性的语言。
- `found.operations_research` 运筹学 — 线性/整数/非线性规划、动态规划、排队、库存、决策分析。
- `found.graph_theory` 图论 — 图、树、最短路、最大流、连通性、匹配、中心性与谱图论。
- `found.stochastic_process` 随机过程 — 马尔可夫链、泊松过程、布朗运动、生灭过程与随机微分方程基础。
- `found.optimization` 优化理论 — 凸集/凸函数、最优性条件（KKT）、对偶、梯度法与收敛性。
- `found.dynamical_systems` 动力系统 — 相空间、平衡点、稳定性、分岔、极限环、混沌与离散映射。
- `found.numerical_computing` 数值计算（科学计算实践） — 浮点、向量化、稀疏矩阵、随机种子、并行与性能分析。

## model (18)
- `model.regression` 回归模型（OLS/岭/Lasso/Elastic Net） — 用线性/正则化线性组合解释或预测连续目标，是所有监督模型的基线。
- `model.time_series` 时间序列模型（ARIMA/ETS/状态空间） — 对按时间排序的数据建模趋势、季节性与自相关，用于预测与结构分析。
- `model.differential_equation` 微分方程模型（ODE/PDE） — 用变化率描述连续过程并求解/拟合参数。
- `model.dynamical_system` 动力系统与稳定性分析 — 研究状态演化、平衡点、周期解、分岔与长期行为。
- `model.evaluation_decision` 评价与决策模型（AHP/熵权/TOPSIS/模糊评价） — 把多指标方案排序或分类，适用于没有单一目标时的综合决策。
- `model.multiobjective_optimization` 多目标优化 — 在冲突目标间求 Pareto 前沿，而非单一最优解。
- `model.combinatorial_optimization` 组合优化（整数规划/调度/路径） — 在离散决策空间（0-1、整数、排序、路径）中优化线性或非线性目标。
- `model.network` 网络模型（图/最短路/最大流/中心性） — 把实体与关系抽象为图，研究连通、传播、流量、脆弱性与中心性。
- `model.game_theory` 博弈论 — 研究多主体策略互动与均衡，预测理性行为与机制效果。
- `model.queueing` 排队论 — 用到达与服务过程刻画等待、拥堵与资源利用率。
- `model.stochastic_simulation` 随机模拟（蒙特卡洛/ABM/离散事件） — 通过随机抽样或个体交互模拟系统，估计分布与风险。
- `model.monte_carlo` 蒙特卡洛方法（专门条目） — 用随机采样做积分、优化、不确定性与假设检验。
- `model.statistical_inference` 统计推断（假设检验/置信区间/回归诊断） — 从样本推断总体，量化不确定性并检验假设。
- `model.bayesian` 贝叶斯建模 — 用先验+似然得到后验，直接给出参数与预测的不确定性。
- `model.spatial_statistics` 空间统计（空间自相关/克里金/空间回归） — 处理空间依赖与区域数据，做空间预测与推断。
- `model.spatiotemporal` 时空建模 — 联合利用空间相关与时间依赖，建模时空场并预测。
- `model.machine_learning` 机器学习与深度学习 — 用树模型/集成/神经网络学习非线性映射，需与基线竞争。
- `model.physics_informed` 物理信息建模（PINN/约束机器学习） — 把物理方程/守恒律/单调性作为损失或结构约束，提升泛化与一致性。

## algorithm (16)
- `alg.lp` 线性规划（单纯形/内点） — 线性目标与线性约束；HiGHS 求解，返回对偶/影子价格。
- `alg.milp` 混合整数线性规划 — 含整数变量；分支定界 + 割平面（HiGHS）。
- `alg.convex` 凸优化 — 凸目标/凸约束，局部即全局；可用 scipy SLSQP/内点；CVXPY 为可选。
- `alg.nonlinear` 非线性规划（SLSQP/trust-constr） — 一般光滑非线性约束优化，局部解，多起点必要。
- `alg.ga` 遗传算法 — 种群、选择、交叉、变异；适合黑箱/离散/非凸。
- `alg.pso` 粒子群算法 — 群体速度-位置更新；连续优化，需调惯性/学习因子。
- `alg.sa` 模拟退火 — Metropolis 接受准则 + 降温；适合组合/非凸。
- `alg.bayesopt` 贝叶斯优化 — 代理模型 + 采集函数（TPE/GP）；适合昂贵黑箱与超参搜索。
- `alg.dp` 动态规划 — 最优子结构+无后效性；示例：0/1 背包。
- `alg.heuristic` 启发式（贪心/局部搜索） — 贪心集合覆盖等；快但有近似比/无保证。
- `alg.monte_carlo` 蒙特卡洛模拟 — 随机采样估计积分/分布；误差 O(n^{-1/2})；需种子与置信区间。
- `alg.numerical_integration` 数值积分 — quad/Simpson/梯形；误差阶与光滑性相关。
- `alg.numerical_differentiation` 数值微分 — 前向/中心差分；噪声敏感，需步长选择/正则化。
- `alg.matrix` 矩阵计算 — 矩阵乘法/分解/求解；避免显式求逆，注意条件数。
- `alg.sparse` 稀疏计算 — 稀疏矩阵存储与线性求解；大规模网格/图问题。
- `alg.parallel` 并行计算 — 多进程/多线程；本机 4 核需限制并发避免过载。

## paper (16)
- `paper.kunsch1989` The Jackknife and the Bootstrap for General Stationary Observations — The Annals of Statistics
- `paper.politis1994` The Stationary Bootstrap — Journal of the American Statistical Association
- `paper.vovk2005` Algorithmic Learning in a Random World — Algorithmic Learning in a Random World
- `paper.villani2009` Optimal Transport — Grundlehren der mathematischen Wissenschaften
- `paper.tibshirani1996` Regression Shrinkage and Selection Via the Lasso — Journal of the Royal Statistical Society Series B: Statistical Methodology
- `paper.raissi2019` Physics-informed neural networks: A deep learning framework for solving forward and inverse problems involving nonlinear partial differential equations — Journal of Computational Physics
- `paper.breiman2001` Random Forests — Machine Learning
- `paper.chen2016` XGBoost — Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining
- `paper.saltelli2008` Global Sensitivity Analysis. The Primer — Global Sensitivity Analysis. The Primer
- `paper.efron1993` An Introduction to the Bootstrap — An Introduction to the Bootstrap
- `paper.rasmussen2006` Gaussian Processes for Machine Learning — Gaussian Processes for Machine Learning
- `paper.boyd2004` Convex Optimization — Convex Optimization
- `paper.hastie2009` The Elements of Statistical Learning — Springer Series in Statistics
- `paper.harris2020` Array programming with NumPy — Nature
- `paper.virtanen2020` SciPy 1.0: fundamental algorithms for scientific computing in Python — Nature Methods
- `paper.hunter2007` Matplotlib: A 2D Graphics Environment — Computing in Science &amp; Engineering

## dataset (4)
- `data.e2026cws` E-2026-CWS 区域云水资源训练题数据 — 2019-2023 年 9 站×4 层×6 小时再分析子集；含历史仿真产品 2015-2018。
- `data.ncep_r1` NCEP/NCAR Reanalysis 1 (pressure levels) — 全球 6 小时再分析，2.5° 网格；E-2026-CWS 的数据源。
- `data.era5` ERA5 再分析 — ECMWF 第五代再分析；需 CDS API 与许可。
- `data.tum_rgbd` TUM RGB-D 数据集 — 室内 RGB-D SLAM 基准（fr1 等）。

## failure (9)
- `fail.leakage_random_split` 随机切分造成时间泄漏 — 把时间序列按随机行切分，训练集混入未来信息，holdout 指标虚高。
- `fail.r2_without_ceiling` 只报 R² 不报可达上界 — R²=0.69 无法判断好坏；目标含不可约噪声时有天花板。
- `fail.ks_only` 只用 KS 检验判断保真度 — 均值近零的重尾变量（如 w）KS 天然很小，误判通过；时间记忆被忽略。
- `fail.conformal_grouping` 共形区间忽略残差异质性 — 残差随 RH 分层的方差不齐，全局 split conformal 覆盖率偏离名义水平。
- `fail.mix_confounding` 配比实验混入样本量效应 — 同时改变真实比例与训练规模，无法区分组成效应与样本量效应。
- `fail.premium_within_spread` 溢价落在测量散布内仍宣称来源差异 — δ<臂间散布时应说“无可测效应”，不能说“真实更好”。
- `fail.fill_zero_as_real` 把 0 填充缺测当真实观测 — q=0 且 RH=0 而 T 正常 → 上游缺测，非真实干大气；会污染模型与总量。
- `fail.unit_pressure_100x` 目标量压力单位 100 倍约定不一致 — 题面定义 p=10^4·L Pa（比物理压力大 100 倍），若按 p=100L 重算 q_s，目标差 100 倍。
- `fail.overclaim_ai` 把 AI 辅助包装成独立科研结论 — 未披露 AI 使用、未保留推导与实验记录，违反竞赛诚信要求。
