"""Multi-agent roles, task DAG and handoff contracts.

The workflow is declarative: roles and tasks are data, so the same definition
can drive a manual protocol, a scheduler, or a future OpenClaw orchestration.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

ROLES: list[dict[str, str]] = [
    {"id": "lead", "name": "主控 Agent", "responsibility": "解析任务、建立 DAG、分配角色、整合结果、主持最终质量验收；不替其他 Agent 编造结论。"},
    {"id": "math_analyst", "name": "数学分析 Agent", "responsibility": "题意形式化、变量/约束/目标定义、可解性分析、数学符号一致性。"},
    {"id": "literature", "name": "文献研究 Agent", "responsibility": "检索与核验文献元数据、提取方法与局限、识别研究空白并标注不确定性。"},
    {"id": "data_analyst", "name": "数据分析 Agent", "responsibility": "数据审计、清洗、缺失/异常机制、泄漏检查、特征与描述统计。"},
    {"id": "modeler", "name": "数学建模 Agent", "responsibility": "从问题出发提出多个候选模型，建立假设、方程与选择依据。"},
    {"id": "algorithm_engineer", "name": "算法开发 Agent", "responsibility": "实现可复现代码、测试、日志、随机种子与实验配置。"},
    {"id": "optimizer", "name": "优化求解 Agent", "responsibility": "优化模型建立、求解器选择、敏感性分析与结果解释。"},
    {"id": "visualizer", "name": "科研绘图 Agent", "responsibility": "按期刊级规范生成服务于论证的图，保证可复现与灰度可辨。"},
    {"id": "writer", "name": "学术写作 Agent", "responsibility": "按证据写论文，数字从 ledger 注入，禁止虚构。"},
    {"id": "validator", "name": "独立验证 Agent", "responsibility": "独立复核建模与实验结论；不得照搬建模 Agent 的自述，须自己重算。"},
    {"id": "reviewer", "name": "论文审稿 Agent", "responsibility": "按 MCM 评分维度审稿，检查逻辑跳跃、过度声称、引用与格式。"},
]

# Task DAG for a MCM 4-day project (or a training problem).
TASKS: list[dict[str, Any]] = [
    {"id": "T1_problem", "owner": "math_analyst", "depends_on": [], "outputs": ["problem_formulation.md"], "acceptance": "问题、变量、目标、约束、子问题依赖齐全；歧义有解释与验算"},
    {"id": "T2_literature", "owner": "literature", "depends_on": [], "outputs": ["literature_review.md", "references.bib"], "acceptance": "每条文献元数据有来源与核验状态；无虚构 DOI"},
    {"id": "T3_data_audit", "owner": "data_analyst", "depends_on": [], "outputs": ["data_audit.json", "data_audit.md"], "acceptance": "缺失、异常、填充值、物理范围、时间结构与泄漏风险全部量化"},
    {"id": "T4_model_candidates", "owner": "modeler", "depends_on": ["T1_problem", "T3_data_audit"], "outputs": ["model_candidates.md"], "acceptance": "至少含基线与两个候选；每个模型有条件、假设、失效条件"},
    {"id": "T5_model_selection_plan", "owner": "lead", "depends_on": ["T4_model_candidates"], "outputs": ["selection_protocol.md"], "acceptance": "预注册指标、切分、阈值与选择规则，防止事后挑模型"},
    {"id": "T6_implementation", "owner": "algorithm_engineer", "depends_on": ["T4_model_candidates"], "outputs": ["experiments/", "runs/"], "acceptance": "可复现运行；配置、种子、环境、输入哈希齐全"},
    {"id": "T7_optimization", "owner": "optimizer", "depends_on": ["T4_model_candidates"], "outputs": ["optimization_results.json"], "acceptance": "目标/约束/求解器/最优性/敏感性均有记录"},
    {"id": "T8_validation", "owner": "validator", "depends_on": ["T6_implementation"], "outputs": ["validation_report.md", "verdicts.json"], "acceptance": "独立重算；给出 PASS/CONDITIONAL_PASS/FAIL/NOT_RUN 与阈值"},
    {"id": "T9_figures", "owner": "visualizer", "depends_on": ["T6_implementation", "T8_validation"], "outputs": ["figures/"], "acceptance": "图可代码重生成；有编号/单位/图例；灰度可辨；服务于论证"},
    {"id": "T10_paper", "owner": "writer", "depends_on": ["T2_literature", "T3_data_audit", "T6_implementation", "T7_optimization", "T8_validation", "T9_figures"], "outputs": ["paper/"], "acceptance": "数字全部来自 ledger；每个主张有证据；AI 使用披露"},
    {"id": "T11_review", "owner": "reviewer", "depends_on": ["T10_paper"], "outputs": ["review_report.md"], "acceptance": "逐项检查逻辑、引用、图表一致性与过度声称"},
    {"id": "T12_final_qa", "owner": "lead", "depends_on": ["T8_validation", "T11_review"], "outputs": ["final_qa.json"], "acceptance": "所有交付物齐全，未解决项显式列出"},
]


@dataclass
class TaskNode:
    id: str
    owner: str
    depends_on: list[str]
    outputs: list[str]
    acceptance: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate_dag(tasks: list[dict[str, Any]] | None = None) -> list[str]:
    """Return topological order; raise on unknown dependency or cycle."""
    tasks = tasks or TASKS
    ids = {t["id"] for t in tasks}
    missing = [(t["id"], d) for t in tasks for d in t["depends_on"] if d not in ids]
    if missing:
        raise ValueError(f"unknown dependencies: {missing}")
    order: list[str] = []
    visiting: set[str] = set()
    visited: set[str] = set()
    by_id = {t["id"]: t for t in tasks}

    def visit(n: str) -> None:
        if n in visited:
            return
        if n in visiting:
            raise ValueError(f"cycle detected at {n}")
        visiting.add(n)
        for d in by_id[n]["depends_on"]:
            visit(d)
        visiting.remove(n)
        visited.add(n)
        order.append(n)

    for t in tasks:
        visit(t["id"])
    return order


def parallel_layers(tasks: list[dict[str, Any]] | None = None) -> list[list[str]]:
    """Group tasks into parallel execution layers."""
    tasks = tasks or TASKS
    by_id = {t["id"]: t for t in tasks}
    depth: dict[str, int] = {}

    def d(n: str) -> int:
        if n in depth:
            return depth[n]
        deps = by_id[n]["depends_on"]
        depth[n] = 0 if not deps else 1 + max(d(dep) for dep in deps)
        return depth[n]
    for t in tasks:
        d(t["id"])
    layers: dict[int, list[str]] = {}
    for n, k in depth.items():
        layers.setdefault(k, []).append(n)
    return [layers[k] for k in sorted(layers)]


def to_json() -> dict[str, Any]:
    return {"roles": ROLES, "tasks": TASKS, "topological_order": validate_dag(),
            "parallel_layers": parallel_layers()}
