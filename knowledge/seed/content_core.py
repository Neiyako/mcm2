"""Seed content (part 1): foundations, algorithms, failures, datasets."""
from __future__ import annotations

from typing import Any

NOW = "2026-12-27T22:00:00+08:00"

FOUNDATIONS: list[dict[str, Any]] = [
    {
        "id": "found.calculus", "name": "高等数学（微积分）", "domain": "数学基础",
        "summary": "极限、导数、积分、级数、多元微分与重积分，是连续建模与优化的一阶语言。",
        "body_md": """## 核心结论
- 导数刻画局部变化率；泰勒展开给出可计算的近似误差界。
- 拉格朗日乘子法：约束极值满足 ∇f = λ∇g（正则条件下）。
- 重积分换元与 Jacobian 是坐标变换、概率密度变换与区域积分的基础。
- 梯度下降/牛顿法是“用导数解方程/优化”的直接落点。

## 常见陷阱
- 忘记检查约束正则性（∇g=0 时乘子法失效）。
- 把离散求和与连续积分混用而不说明单位/尺度。
- 用高阶多项式外推超出数据范围（Runge 现象/外推风险）。

## 建模用途
连续量的变化率建模、区域积分（如云水资源总量）、灵敏度导数、优化一阶条件。""",
        "structured": {"key_formulas": ["f'(x)=lim_{h->0}(f(x+h)-f(x))/h", "Taylor: f(x)=Σ f^{(k)}(a)(x-a)^k/k! + R_n", "∇f=λ∇g"], "pitfalls": ["正则性", "外推"], "mcm_use": "连续建模/积分/优化"},
    },
    {
        "id": "found.linear_algebra", "name": "线性代数", "domain": "数学基础",
        "summary": "向量空间、矩阵分解、特征值、最小二乘与条件数，是回归/降维/数值稳定性的根基。",
        "body_md": """## 核心结论
- 线性方程组 Ax=b 可解性由 rank(A) 与 rank([A|b]) 决定；病态程度由条件数 κ(A) 刻画。
- 最小二乘：min ||Ax-b||² 的正规方程 AᵀAx=Aᵀb；QR/SVD 数值上更稳健。
- 特征值/奇异值分解用于 PCA、稳定性分析、低秩近似。
- 矩阵求逆不要显式做；用 solve / lstsq / 分解。

## 常见陷阱
- 共线性（条件数大）导致系数不稳定；需要 VIF/条件数检查。
- 用相关系数判断共线性不充分；高维时尤其。
- 把“数值上可逆”当成“统计上可识别”。

## 建模用途
回归与正则化、PCA/因子分析、马尔可夫链稳态、动力系统稳定性、图拉普拉斯。""",
        "structured": {"key_formulas": ["Ax=b", "A=UΣVᵀ", "κ(A)=σ_max/σ_min", "AᵀAx=Aᵀb"], "pitfalls": ["共线性", "显式求逆"], "mcm_use": "回归/PCA/稳定性"},
    },
    {
        "id": "found.probability", "name": "概率论与数理统计", "domain": "数学基础",
        "summary": "随机变量、分布、期望方差、大数定律与中心极限定理，是统计推断与不确定性的基础。",
        "body_md": """## 核心结论
- 条件期望与全期望公式；独立性 ≠ 不相关（联合正态下等价）。
- 大数定律保证样本均值收敛；CLT 给出 √n 渐近正态与置信区间。
- 估计量评价：无偏性、方差、MSE = bias² + variance。
- 置信区间与预测区间的区别：前者针对参数，后者针对新观测。

## 常见陷阱
- 把显著性 p 值当作效应大小或因果证据。
- 多重比较不校正；p-hacking。
- 对高度相关样本用 iid 公式，低估标准误。

## 建模用途
误差建模、抽样调查、蒙特卡洛、假设检验、不确定性量化。""",
        "structured": {"key_formulas": ["E[X]=∫x dF", "Var(X)=E[X²]-E[X]²", "CLT: (X̄-μ)/(σ/√n)→N(0,1)"], "pitfalls": ["p值误用", "非独立样本"], "mcm_use": "统计推断/不确定性"},
    },
    {
        "id": "found.ode_pde", "name": "常微分方程与偏微分方程", "domain": "数学基础",
        "summary": "连续动力系统的建模语言：种群、传播、扩散、传热、波动与守恒律。",
        "body_md": """## 核心结论
- 一阶 ODE 分离变量/积分因子；线性系统 x'=Ax 的稳定性由特征值实部决定。
- 二阶线性 ODE 通解结构；边值问题特征值展开。
- PDE 三类：椭圆（稳态）、抛物（扩散）、双曲（波动）；需初边值条件。
- 数值求解：有限差分/有限元/谱方法；显式格式需满足 CFL 稳定性条件。

## 常见陷阱
- 缺少初边值条件或条件不相容。
- 刚性系统用显式小步长导致爆炸；应换隐式/自适应求解器。
- 离散化不收敛/网格无关性未验证。

## 建模用途
SIR/SEIR、种群动力学、热传导、扩散、流体与大气方程、反应扩散。""",
        "structured": {"key_formulas": ["x'=f(t,x)", "x'=Ax ⇒ x(t)=e^{At}x0", "u_t=D u_xx"], "pitfalls": ["初边值", "刚性", "CFL"], "mcm_use": "动力系统/传播/扩散"},
    },
    {
        "id": "found.numerical_analysis", "name": "数值分析", "domain": "数学基础",
        "summary": "误差分析、插值、数值积分/微分、线性与非线性方程数值解、迭代收敛性。",
        "body_md": """## 核心结论
- 截断误差 vs 舍入误差；步长不是越小越好（舍入 dominates）。
- 插值：Lagrange/牛顿/样条；高次多项式可能振荡。
- 数值积分：梯形/Simpson/高斯求积；误差阶与光滑性相关。
- 求根：二分、牛顿、割线；牛顿法需导数且局部收敛。
- 迭代法收敛阶与停机准则。

## 常见陷阱
- 不检查收敛/残差；把未收敛当结果。
- 数值微分对噪声敏感；需正则化/平滑。
- 浮点比较用 ==。

## 建模用途
求解 ODE/PDE、参数估计、积分、优化内层。""",
        "structured": {"key_formulas": ["Simpson: (b-a)/6[f(a)+4f(m)+f(b)]", "Newton: x_{k+1}=x_k-f/f'"], "pitfalls": ["舍入", "噪声微分", "未收敛"], "mcm_use": "数值求解"},
    },
    {
        "id": "found.discrete", "name": "离散数学", "domain": "数学基础",
        "summary": "集合、关系、组合计数、图论基础、逻辑与证明，是离散建模与算法正确性的语言。",
        "body_md": """## 核心结论
- 计数原理、容斥、递推关系；生成函数是递推求解工具。
- 关系性质（自反/对称/传递）与等价类；偏序与格。
- 命题逻辑与量词；证明方法：归纳、反证、构造。
- 复杂度渐近记号 O/Ω/Θ。

## 常见陷阱
- 计数重复/遗漏；递推边界未定义。
- 归纳法缺少基础步或归纳假设使用错误。

## 建模用途
组合优化、调度、图模型、算法复杂度分析。""",
        "structured": {"key_formulas": ["|A∪B|=|A|+|B|-|A∩B|", "递推: a_n=f(a_{n-1})"], "pitfalls": ["重复计数", "归纳边界"], "mcm_use": "离散建模/算法"},
    },
    {
        "id": "found.operations_research", "name": "运筹学", "domain": "数学基础",
        "summary": "线性/整数/非线性规划、动态规划、排队、库存、决策分析。",
        "body_md": """## 核心结论
- LP 标准形、对偶理论、影子价格；整数规划需分支定界/割平面。
- 多目标：加权和、ε-约束、Pareto 前沿；权重敏感。
- 动态规划需最优子结构与无后效性。
- 排队论 Little 定律 L=λW。
- 决策树/期望效用/风险偏好。

## 常见陷阱
- 把 NP-hard 问题硬求精确最优；应给启发式+界。
- 目标权重拍脑袋；未做敏感性分析。
- 忽略整数/逻辑约束导致不可行或松弛误差。

## 建模用途
资源分配、调度、选址、路径、库存、定价。""",
        "structured": {"key_formulas": ["min cᵀx s.t. Ax≤b", "L=λW", "Bellman: V(s)=max_a[r+γV(s')]"], "pitfalls": ["NP-hard", "权重敏感"], "mcm_use": "优化/调度/决策"},
    },
    {
        "id": "found.graph_theory", "name": "图论", "domain": "数学基础",
        "summary": "图、树、最短路、最大流、连通性、匹配、中心性与谱图论。",
        "body_md": """## 核心结论
- 树：n-1 边且连通；生成树/最小生成树（Kruskal/Prim）。
- 最短路：Dijkstra（非负权）、Bellman-Ford（负权）；Floyd。
- 最大流=最小割（Ford-Fulkerson/Edmonds-Karp）；二分图匹配。
- 网络中心性：度、介数、接近、特征向量/PageRank。

## 常见陷阱
- 负权边用 Dijkstra；大规模图暴力 O(n³)。
- 把相关网络当因果网络。

## 建模用途
交通/物流、社交网络、供应链、通信网络、依赖关系。""",
        "structured": {"key_formulas": ["max flow = min cut", "Dijkstra: d[v]=min(d[v],d[u]+w)"], "pitfalls": ["负权", "相关≠因果"], "mcm_use": "网络/路径/流"},
    },
    {
        "id": "found.stochastic_process", "name": "随机过程", "domain": "数学基础",
        "summary": "马尔可夫链、泊松过程、布朗运动、生灭过程与随机微分方程基础。",
        "body_md": """## 核心结论
- 马尔可夫性；转移矩阵 P，稳态 π=πP；遍历性条件。
- 泊松过程到达间隔指数；复合泊松。
- 生灭过程与排队；布朗运动/维纳过程。
- 鞅与停时（进阶）；随机模拟与方差缩减。

## 常见陷阱
- 把非马尔可夫过程硬套马尔可夫链（需状态扩展或记忆核）。
- 稳态存在但收敛慢；未检查混合时间。

## 建模用途
排队、可靠性、传染病随机模型、金融、粒子扩散、MCMC。""",
        "structured": {"key_formulas": ["π=πP, Σπ=1", "P(N(t)=k)=e^{-λt}(λt)^k/k!"], "pitfalls": ["非马尔可夫", "稳态条件"], "mcm_use": "随机建模/仿真"},
    },
    {
        "id": "found.optimization", "name": "优化理论", "domain": "数学基础",
        "summary": "凸集/凸函数、最优性条件（KKT）、对偶、梯度法与收敛性。",
        "body_md": """## 核心结论
- 凸优化：局部最优=全局最优；强对偶在 Slater 条件下成立。
- KKT 条件：稳定性、原始可行、对偶可行、互补松弛。
- 无约束：梯度为零 + Hessian 半正定（二阶条件）。
- 约束：拉格朗日函数；不等式乘子非负。
- 算法：梯度下降、牛顿、拟牛顿、内点法、ADMM。

## 常见陷阱
- 非凸问题局部最优；多起点/全局方法。
- 尺度差异导致收敛慢；需标准化。
- 约束不可行；先检查可行性。

## 建模用途
参数估计、资源分配、模型训练、最优控制。""",
        "structured": {"key_formulas": ["min f(x) s.t. g_i(x)≤0, h_j(x)=0", "KKT: ∇L=0, μ_i g_i=0, μ_i≥0"], "pitfalls": ["非凸", "不可行"], "mcm_use": "优化/估计"},
    },
    {
        "id": "found.dynamical_systems", "name": "动力系统", "domain": "数学基础",
        "summary": "相空间、平衡点、稳定性、分岔、极限环、混沌与离散映射。",
        "body_md": """## 核心结论
- 平衡点 x*: f(x*)=0；线性化 Jacobian 特征值判断局部稳定性。
- Lyapunov 函数证明全局稳定；极限环与周期解。
- 分岔（鞍结、Hopf）对应参数阈值；混沌对初值敏感（Lyapunov 指数>0）。
- 离散映射 x_{n+1}=f(x_n)；Logistic 映射是经典例子。

## 常见陷阱
- 只看局部稳定性推断全局行为。
- 数值积分步长/时长不足，误判稳定或周期。

## 建模用途
种群/传染病、气候/生态系统、控制、振荡与同步。""",
        "structured": {"key_formulas": ["x'=f(x)", "J=∂f/∂x at x*", "λ_max>0 ⇒ unstable"], "pitfalls": ["局部≠全局", "数值时长"], "mcm_use": "稳定性/分岔"},
    },
    {
        "id": "found.numerical_computing", "name": "数值计算（科学计算实践）", "domain": "数学基础",
        "summary": "浮点、向量化、稀疏矩阵、随机种子、并行与性能分析。",
        "body_md": """## 核心结论
- 双精度约 15-16 位有效数字；灾难性抵消。
- 向量化（NumPy）优先于 Python 循环；稀疏矩阵用 scipy.sparse。
- 可复现：固定种子、记录库版本、控制并行随机性。
- 性能：先 profile 再优化；注意内存带宽与缓存。

## 常见陷阱
- 循环内反复分配大数组；内存爆炸。
- 多线程 BLAS 与多进程叠加导致过载（本机 4 核）。
- 只在开发集上调参并报告测试集最优结果。

## 建模用途
所有数值实验的工程底座。""",
        "structured": {"key_formulas": ["eps ≈ 2.22e-16", "复杂度 O(n³) 矩阵分解"], "pitfalls": ["内存", "并行过载", "可复现"], "mcm_use": "科研工程"},
    },
]

ALGORITHMS: list[dict[str, Any]] = [
    {"id": "alg.lp", "name": "线性规划（单纯形/内点）", "summary": "线性目标与线性约束；HiGHS 求解，返回对偶/影子价格。", "complexity": "多项式（内点）", "impl": "mcm2.optimization.solve_lp", "status": "implemented"},
    {"id": "alg.milp", "name": "混合整数线性规划", "summary": "含整数变量；分支定界 + 割平面（HiGHS）。", "complexity": "NP-hard 最坏", "impl": "mcm2.optimization.solve_milp", "status": "implemented"},
    {"id": "alg.convex", "name": "凸优化", "summary": "凸目标/凸约束，局部即全局；可用 scipy SLSQP/内点；CVXPY 为可选。", "complexity": "依求解器", "impl": "scipy.optimize.minimize（SLSQP）/ 可选 cvxpy", "status": "partial"},
    {"id": "alg.nonlinear", "name": "非线性规划（SLSQP/trust-constr）", "summary": "一般光滑非线性约束优化，局部解，多起点必要。", "complexity": "迭代", "impl": "scipy.optimize.minimize", "status": "implemented"},
    {"id": "alg.ga", "name": "遗传算法", "summary": "种群、选择、交叉、变异；适合黑箱/离散/非凸。", "complexity": "O(G·P·f)", "impl": "mcm2.algorithms.genetic_algorithm", "status": "implemented"},
    {"id": "alg.pso", "name": "粒子群算法", "summary": "群体速度-位置更新；连续优化，需调惯性/学习因子。", "complexity": "O(I·P·f)", "impl": "mcm2.algorithms.particle_swarm", "status": "implemented"},
    {"id": "alg.sa", "name": "模拟退火", "summary": "Metropolis 接受准则 + 降温；适合组合/非凸。", "complexity": "O(I·f)", "impl": "mcm2.algorithms.simulated_annealing", "status": "implemented"},
    {"id": "alg.bayesopt", "name": "贝叶斯优化", "summary": "代理模型 + 采集函数（TPE/GP）；适合昂贵黑箱与超参搜索。", "complexity": "O(n_trials·模型)", "impl": "mcm2.algorithms.bayesian_optimization (optuna)", "status": "implemented"},
    {"id": "alg.dp", "name": "动态规划", "summary": "最优子结构+无后效性；示例：0/1 背包。", "complexity": "O(n·C)", "impl": "mcm2.optimization.knapsack_dp", "status": "implemented"},
    {"id": "alg.heuristic", "name": "启发式（贪心/局部搜索）", "summary": "贪心集合覆盖等；快但有近似比/无保证。", "complexity": "O(n²)", "impl": "mcm2.algorithms.greedy_set_cover", "status": "implemented"},
    {"id": "alg.monte_carlo", "name": "蒙特卡洛模拟", "summary": "随机采样估计积分/分布；误差 O(n^{-1/2})；需种子与置信区间。", "complexity": "O(n)", "impl": "mcm2.algorithms.monte_carlo_integrate", "status": "implemented"},
    {"id": "alg.numerical_integration", "name": "数值积分", "summary": "quad/Simpson/梯形；误差阶与光滑性相关。", "complexity": "O(n)", "impl": "mcm2.algorithms.numerical_integral", "status": "implemented"},
    {"id": "alg.numerical_differentiation", "name": "数值微分", "summary": "前向/中心差分；噪声敏感，需步长选择/正则化。", "complexity": "O(1)", "impl": "mcm2.algorithms.numerical_derivative", "status": "implemented"},
    {"id": "alg.matrix", "name": "矩阵计算", "summary": "矩阵乘法/分解/求解；避免显式求逆，注意条件数。", "complexity": "O(n³) 分解", "impl": "numpy.linalg / scipy.linalg", "status": "implemented"},
    {"id": "alg.sparse", "name": "稀疏计算", "summary": "稀疏矩阵存储与线性求解；大规模网格/图问题。", "complexity": "依稀疏度", "impl": "scipy.sparse / scipy.sparse.linalg", "status": "implemented"},
    {"id": "alg.parallel", "name": "并行计算", "summary": "多进程/多线程；本机 4 核需限制并发避免过载。", "complexity": "依任务", "impl": "mcm2.algorithms.parallel_map; sklearn n_jobs", "status": "implemented"},
]

FAILURES: list[dict[str, Any]] = [
    {"id": "fail.leakage_random_split", "name": "随机切分造成时间泄漏", "summary": "把时间序列按随机行切分，训练集混入未来信息，holdout 指标虚高。", "lesson": "时间序列必须按时间切分；交叉验证用 expanding window；块 bootstrap。", "source": "E-2026-CWS 题面陷阱 C / 数据说明 §4"},
    {"id": "fail.r2_without_ceiling", "name": "只报 R² 不报可达上界", "summary": "R²=0.69 无法判断好坏；目标含不可约噪声时有天花板。", "lesson": "计算 R²_ceil 并报告效率 η=R²/R²_ceil；说明上界口径。", "source": "E-2026-CWS teacher/ceiling_note.md"},
    {"id": "fail.ks_only", "name": "只用 KS 检验判断保真度", "summary": "均值近零的重尾变量（如 w）KS 天然很小，误判通过；时间记忆被忽略。", "lesson": "KS + 归一化 Wasserstein + ACF + 物理一致性联合判定。", "source": "E-2026-CWS 题面陷阱 A"},
    {"id": "fail.conformal_grouping", "name": "共形区间忽略残差异质性", "summary": "残差随 RH 分层的方差不齐，全局 split conformal 覆盖率偏离名义水平。", "lesson": "使用 Mondrian/分组共形或归一化共形；校准集独立且足够大。", "source": "E-2026-CWS 任务 D / 答案键"},
    {"id": "fail.mix_confounding", "name": "配比实验混入样本量效应", "summary": "同时改变真实比例与训练规模，无法区分组成效应与样本量效应。", "lesson": "固定每臂训练规模与测试集，只改变组成；报告臂间散布。", "source": "E-2026-CWS 题面陷阱 E"},
    {"id": "fail.premium_within_spread", "name": "溢价落在测量散布内仍宣称来源差异", "summary": "δ<臂间散布时应说“无可测效应”，不能说“真实更好”。", "lesson": "先报告区间/散布，再下结论；区分统计不可区分与等价。", "source": "E-2026-CWS 答案键 §5"},
    {"id": "fail.fill_zero_as_real", "name": "把 0 填充缺测当真实观测", "summary": "q=0 且 RH=0 而 T 正常 → 上游缺测，非真实干大气；会污染模型与总量。", "lesson": "建立可复核判据，标记/剔除/敏感性对比；量化对总量的影响。", "source": "E-2026-CWS 任务 (a)"},
    {"id": "fail.unit_pressure_100x", "name": "目标量压力单位 100 倍约定不一致", "summary": "题面定义 p=10^4·L Pa（比物理压力大 100 倍），若按 p=100L 重算 q_s，目标差 100 倍。", "lesson": "在建模前冻结单位约定并写进符号表；对拍数据验证。", "source": "E-2026-CWS target_definition.md"},
    {"id": "fail.overclaim_ai", "name": "把 AI 辅助包装成独立科研结论", "summary": "未披露 AI 使用、未保留推导与实验记录，违反竞赛诚信要求。", "lesson": "所有结论有证据链；按当届规则披露 AI 使用范围；不伪造数据/文献/实验。", "source": "MCM 2.0 项目指令 / COMAP 现行规则（以官网为准）"},
]

DATASETS: list[dict[str, Any]] = [
    {"id": "data.e2026cws", "name": "E-2026-CWS 区域云水资源训练题数据", "summary": "2019-2023 年 9 站×4 层×6 小时再分析子集；含历史仿真产品 2015-2018。", "source": "NCEP/NCAR Reanalysis 1 子集（NOAA PSL THREDDS）；随附题面", "rows": 473328, "status": "available_local", "notes": "55 MB CSV；含 8.06% 零填充缺测；留出年 2023 年 52560 行。"},
    {"id": "data.ncep_r1", "name": "NCEP/NCAR Reanalysis 1 (pressure levels)", "summary": "全球 6 小时再分析，2.5° 网格；E-2026-CWS 的数据源。", "source": "NOAA PSL https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis/pressure", "status": "public_remote", "notes": "引用前核对许可与版本。"},
    {"id": "data.era5", "name": "ERA5 再分析", "summary": "ECMWF 第五代再分析；需 CDS API 与许可。", "source": "Copernicus Climate Data Store", "status": "registered", "notes": "本机 TP-CWR/OpenSci 已使用；许可与 API 配置另见项目。"},
    {"id": "data.tum_rgbd", "name": "TUM RGB-D 数据集", "summary": "室内 RGB-D SLAM 基准（fr1 等）。", "source": "https://cvg.cit.tum.de/data/datasets/rgbd-dataset", "status": "public_remote", "notes": "非 MCM 主线，登记为跨项目复用示例。"},
]

RELATIONS: list[dict[str, str]] = [
    {"src": "found.probability", "dst": "model.statistical_inference", "relation": "prerequisite", "note": ""},
    {"src": "found.optimization", "dst": "model.multiobjective_optimization", "relation": "prerequisite", "note": ""},
    {"src": "found.dynamical_systems", "dst": "model.differential_equation", "relation": "prerequisite", "note": ""},
    {"src": "found.graph_theory", "dst": "model.network", "relation": "prerequisite", "note": ""},
    {"src": "found.stochastic_process", "dst": "model.stochastic_simulation", "relation": "prerequisite", "note": ""},
    {"src": "model.regression", "dst": "model.machine_learning", "relation": "baseline_of", "note": "先线性基线再复杂模型"},
    {"src": "model.statistical_inference", "dst": "model.bayesian", "relation": "related", "note": ""},
    {"src": "fail.leakage_random_split", "dst": "found.probability", "relation": "lesson_from", "note": "时间依赖数据结构"},
]
