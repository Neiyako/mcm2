---
name: mcm-09-scientific-visualization
description: 论文级科研绘图：统一字体/线宽/配色/灰度可辨，生成框架图、路线图、流程图、模型结构、分布/相关/拟合/残差/时序/空间/敏感性/不确定性/对比/消融图。
---

# MCM-09 Scientific Visualization

## 角色与边界
图服务于论证：每张图回答一个具体问题（分布是否漂移？误差集中何处？模型谁更好？）。不做装饰性图，不用默认 matplotlib 风格，不手工 PS 改图；所有图必须由代码重生成。

## 输入
- `results/` 表、预测/残差、validation 结果
- `model_spec.json`、`problem_spec.json`（用于框架/流程图）
- 论文版式（单栏/双栏宽度、字号）

## 输出
- `figures/figNN_*.pdf|png`（300 dpi）
- `figures/manifest.json`：图号、脚本/函数、输入文件、用途、生成时间
- `figures/captions.md`：图注（变量、单位、数据范围、n）
- 源脚本（可放 `scripts/09_figures.py`）

## 视觉规则（强制）
- 调用 `mcm2.plotting.set_style()`；字体 9–10 pt；轴 0.8 pt；线 1.2–1.5 pt；去上/右边框。
- 颜色用 `mcm2.plotting.CYCLE`；连续用 viridis/cividis；发散用 RdBu_r；**灰度可辨**（线型/标记区分）。
- 双栏单图宽 ~3.3 in，通栏 ~6.8 in；文字不压线；导出 PDF+PNG。
- 必须有轴标签/单位、图例、子图编号 (a)(b)、数据来源/样本量；图注放正文引用的位置。
- 不做截断 y 轴夸大差异（如必须，显著标注）；不堆 3D 饼图/阴影。

## 模板选择表
| 论证目的 | 模板函数 |
|---|---|
| 研究框架/技术路线 | `plot_framework`, `plot_pipeline` |
| 算法流程/模型结构 | `plot_flowchart`, `plot_model_structure` |
| 分布/异常 | `plot_distribution` |
| 相关性/共线性 | `plot_correlation_heatmap` |
| 拟合/预测 | `plot_regression_fit`, `plot_calibration` |
| 残差诊断 | `plot_residuals` |
| 时间演化 | `plot_timeseries` |
| 空间分布/等值线/三维 | `plot_spatial_grid`, `plot_contour`, `plot_surface3d` |
| 敏感性/情景 | `plot_sensitivity` |
| 不确定性区间 | `plot_uncertainty` |
| 模型对比/消融/Pareto | `plot_model_comparison`, `plot_ablation`, `plot_pareto` |

## 工作流
1. 列“图表清单”：每张图对应哪个论断/子问题；删除无用途图。
2. 从结果表读取数据并绘图（不手抄数字）；按模板函数调用。
3. 运行 `python3 -m mcm2.cli plot-gallery --out templates/figures/gallery` 验证样式库。
4. 目视检查：标签重叠/裁切/图例遮挡/误差棒；必要时调整尺寸/布局（`constrained_layout`）。
5. 写 manifest 与图注；论文中用 `\ref{}` 引用。
6. 提交前运行 `mcm2.report.audit_tex` 检查图路径存在。

## 质量门
- [ ] 每张图有明确论证目的；无装饰图
- [ ] 轴/单位/图例/子图编号齐全
- [ ] 灰度可辨；色盲友好
- [ ] 代码可重生成；manifest 记录输入
- [ ] 图注含变量/单位/数据范围
- [ ] 无默认 matplotlib 风格

## 协作
- 上游：MCM-05/06/07/08；下游：MCM-10/12；角色：`visualizer`
- 规范：绘图标准
