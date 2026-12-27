# MCM Coding Standard v2.0

> 适用于所有 MCM Skills 与 `mcm2` 科研代码。目标：可读、可测、可复现、可交接。

## 1. 结构与职责

- 优先使用 `mcm2` 已有模块（data/stats/models/validation/optimization/plotting/report），不重复造轮子。
- 一个脚本只做一件事：`01_audit.py` → `02_fit.py` → `03_validate.py` → `04_figures.py`；阶段间用文件（JSON/CSV）传递。
- 实验脚本必须接受 `--config` 或显式参数；路径相对项目根解析，禁止硬编码 `/Users/...`。
- 随机种子、数据版本、代码提交、环境版本写入 `manifest.json`（`mcm2.core.Experiment`）。

## 2. Python 规范

- Python ≥ 3.11；使用 `from __future__ import annotations`；公共函数写类型标注与 docstring。
- 模块级常量大写；配置用 dataclass/dict，禁止魔法数字散落。
- 异常：输入错误抛 `ValueError`；不要 `except: pass` 吞错；可选依赖缺失时给出可操作提示。
- 日志：用 `logging` 或 `mcm2.core.configure_logging`，不 `print` 调试信息进结果文件。
- 数值：固定 `np.random.default_rng(seed)`；避免对浮点数用 `==`；注意 NaN/inf；大数组用向量化。
- 数据：原始数据只读；派生数据写 `results/` 或 `data/derived/` 并带生成脚本。
- 性能：本机 4 核 / 13 GB，无 GPU；默认 `n_jobs<=4`，大计算放后台或远程节点。

## 3. 测试与验收

- 写单元测试放 `tests/`，覆盖公式、边界、随机种子一致性；**由用户运行 pytest，AI 不运行质量门**。
- 每个实验脚本必须有可核验的 stdout/产物；未执行写 `NOT_RUN`，不写 PASS。
- 交付前用 `mcm2.report.audit_tex` 做论文静态审计。

## 4. 禁止

- 禁止硬编码密钥/令牌；禁止把私有数据写入 Git。
- 禁止把模拟数据当真实数据；禁止手工改结果文件；禁止删除原始数据。
- 禁止在论文/报告中伪造数字、引用、DOI 或实验结论。
