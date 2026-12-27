---
name: mcm-08-scientific-computing
description: 科研代码工程：模块化、类型标注、docstring、日志、配置、随机种子、并行、内存、可复现实验与运行清单。
---

# MCM-08 Scientific Computing

## 角色与边界
把模型变成**可复现、可测试、可交接**的科研代码。不发明新模型；不手改结果；不做未记录的交互式操作。

## 输入
- `model_spec.json`、`optimization/model.md`、数据与切分协议
- 计算资源约束（本机 4 核/13 GB/无 GPU；重计算放远程/后台）

## 输出
- `src/` 或 `scripts/`：编号脚本（01_audit.py …）+ 共享模块
- `configs/*.yaml|json`
- `runs/<run_id>/manifest.json`、`metrics.json`、`run.log`
- `tests/`：单元/数值测试（**由用户运行；AI 不跑 pytest**）
- `run_all.sh`：从数据校验到图表的一键入口
- `README_REPRO.md`：命令、环境、预期产物

## 工程规范
1. **模块化**：数据/模型/验证/绘图分离；公共逻辑进 `mcm2` 或项目库，不复制粘贴。
2. **类型与文档**：公共函数有类型标注与 docstring；配置 dataclass/dict 集中管理。
3. **日志与异常**：`logging` 记录参数/路径/耗时；异常给出可操作信息；关键失败不吞。
4. **随机性与并行**：`np.random.default_rng(seed)`；`n_jobs<=4`；多进程注意内存；固定种子写入 manifest。
5. **数值健壮性**：检查 NaN/inf/除零；标准化在训练集拟合；数值积分/优化设置容差；检查收敛。
6. **内存与性能**：向量化；大文件分块/只读必要列；profile 后再优化；避免 13 GB 内存溢出。
7. **可复现**：`mcm2.core.Experiment` 记录输入/输出 SHA-256、环境、git commit、耗时。
8. **测试**：为公式/边界/种子一致性写测试与验收标准；不在 AI 侧运行 pytest/ruff/mypy；报告“未运行测试，由用户执行”。

## 工作流
1. 读 `model_spec.json` 与数据审计；列实现任务清单（输入/输出/校验）。
2. 写配置与数据加载；先跑通最小闭环（小样本/一折）。
3. 实现模型/优化/验证；每次运行用 `Experiment` 记录。
4. 生成表/图/指标 JSON；运行 `run_all.sh` 复现。
5. 写 `README_REPRO.md` 与测试；提交代码与 manifest。

## 质量门
- [ ] 任一结果可从 `run_all.sh` 重算
- [ ] manifest 含 seed/环境/git/输入输出哈希
- [ ] 无硬编码绝对 Mac 路径/密钥
- [ ] 禁止 `except: pass`；关键错误可诊断
- [ ] 测试已写且给出验收标准；**未运行测试，由用户执行**
- [ ] 资源使用在限制内（并发/内存）

## 协作
- 上游：MCM-03/05/06；下游：MCM-07/09/10/12；角色：`algorithm_engineer`
- 规范：编码/复现标准
