# MCM Plotting Standard v2.0

> 图必须服务论证，不追求“好看”。统一视觉语言，保证论文双栏/单栏、灰度打印与复现。

## 1. 视觉系统

- 统一入口：`mcm2.plotting.set_style()`；禁止 matplotlib 默认样式直接提交。
- 字体：英文 DejaVu Sans / 中文 Noto Sans CJK SC 回退；全文字号 9–10 pt，标题 +1 pt，刻度 −1 pt。
- 线宽：坐标轴 0.8 pt；曲线 1.2–1.5 pt；网格 0.6 pt 浅灰；误差棒 capsize 2。
- 边距：去掉上/右边框；标题左对齐；图例无边框；多子图用 `constrained_layout` 或显式 `bbox_inches="tight"`。
- 色彩：使用 `mcm2.plotting.CYCLE`（蓝/琥珀/青/砖红/紫/绿），色盲友好、低饱和；
  连续量用 `viridis`/`cividis`；发散量用 `RdBu_r`。禁止多色高饱和彩虹色。
- 灰度可辨：不同系列同时使用线型（实/虚/点）或标记（o/s/^）；不只靠颜色区分。
- 输出：同时保存 300 dpi PNG 与矢量 PDF；文件名 `figNN_<topic>.pdf`，不空格。

## 2. 必须包含

- 坐标轴名称与单位（如 `RH (%)`, `CWC (kg kg⁻¹)`）；刻度方向向外。
- 图例/色条；子图编号 (a)(b)(c)；必要时注明数据来源与样本量 n。
- 数学符号与正文一致（见数学符号标准）。

## 3. 模板库（`mcm2.plotting`）

- 研究框架图 `plot_framework`、技术路线 `plot_pipeline`、算法流程 `plot_flowchart`、模型结构 `plot_model_structure`
- 分布 `plot_distribution`、相关性热力 `plot_correlation_heatmap`、回归拟合 `plot_regression_fit`
- 残差 `plot_residuals`、时间序列 `plot_timeseries`、不确定性 `plot_uncertainty`
- 空间网格 `plot_spatial_grid`、等值线 `plot_contour`、三维曲面 `plot_surface3d`
- 敏感性 `plot_sensitivity`、优化 Pareto `plot_pareto`、模型比较 `plot_model_comparison`、消融 `plot_ablation`、校准 `plot_calibration`

## 4. 禁止

- 禁止无代码来源的图（每张图必须能由脚本重生成）。
- 禁止用图掩盖不利结果；非显著/失败结果同样要画。
- 禁止截图上粘贴 Excel 图；禁止三维饼图/过度装饰。
- 禁止把 y 轴截断以夸大差异而不标注。
