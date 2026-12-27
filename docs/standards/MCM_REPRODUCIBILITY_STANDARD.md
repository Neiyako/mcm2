# MCM Reproducibility Standard v2.0

## 1. 三层可复现

1. **数据可追溯**：原始数据只读 + SHA-256 + 来源/许可/时间；派生数据有生成脚本。
2. **计算可复现**：固定随机种子；记录 Python/库版本；配置文件化；一键运行脚本。
3. **结论可核查**：每个数字/图/表可由代码重算；论文数字由 ledger 注入；失败与未运行如实记录。

## 2. 文件约定

```
project/
  data/raw/          只读原始数据（不入 Git，记录哈希）
  data/derived/      派生数据（脚本可重建）
  configs/           运行配置
  src/ or scripts/   代码
  runs/<run_id>/     manifest.json metrics.json run.log outputs/
  results/           汇总表与图
  paper/             论文源文件
```

## 3. 环境记录

- `mcm2.core.environment_snapshot()` 写入 manifest（Python、平台、关键包版本、git 状态）。
- 缺包时记录“可选依赖缺失”，不静默降级。
- 不在代码/日志/Git 中写密钥。

## 4. 一键复现

- 每个压力测试/项目提供 `run_all.sh` 或 `Makefile`：从数据校验到图表/报告。
- 运行后用 `mcm2.core.sha256_file` 校验关键输出；记录运行耗时。
- 复现失败要给出：命令、环境、错误、已尝试的修复；不得伪造成功。

## 5. 版本管理

- Git：主分支 `main`，开发分支 `feat/...`；每次阶段交付提交一次并写 CHANGELOG。
- 版本号：`2.0.x`（基础设施）；知识库/技能变更记录在 `docs/CHANGELOG.md`。
- 退役资产：保留备份 tar + SHA-256 + 回滚说明；删除前确认无引用。
