"""Optimization utilities: LP/MILP, assignment, multi-objective Pareto, network flow."""
from __future__ import annotations

from typing import Any, Sequence

import numpy as np
from scipy.optimize import linprog, milp, LinearConstraint, Bounds, linear_sum_assignment


def solve_lp(
    c: Sequence[float],
    A_ub: np.ndarray | None = None,
    b_ub: Sequence[float] | None = None,
    A_eq: np.ndarray | None = None,
    b_eq: Sequence[float] | None = None,
    bounds: Sequence[tuple[float | None, float | None]] | None = None,
) -> dict[str, Any]:
    """Solve min c^T x subject to linear constraints."""
    res = linprog(np.asarray(c, float), A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq,
                  bounds=bounds, method="highs")
    return {
        "success": bool(res.success), "status": int(res.status), "message": res.message,
        "x": res.x.tolist() if res.x is not None else None,
        "objective": float(res.fun) if res.fun is not None else None,
        "slack": res.slack.tolist() if getattr(res, "slack", None) is not None else None,
        "marginals": res.ineqlin.marginals.tolist() if getattr(res, "ineqlin", None) else None,
    }


def solve_milp(
    c: Sequence[float],
    *,
    integrality: Sequence[int] | None = None,
    A: np.ndarray | None = None,
    lb: Sequence[float] | None = None,
    ub: Sequence[float] | None = None,
    bounds: Sequence[tuple[float, float]] | None = None,
) -> dict[str, Any]:
    """Solve a mixed-integer linear program via HiGHS."""
    n = len(c)
    integrality = np.ones(n, dtype=int) if integrality is None else np.asarray(integrality, dtype=int)
    constraints = []
    if A is not None and lb is not None and ub is not None:
        constraints.append(LinearConstraint(np.asarray(A, float), np.asarray(lb, float), np.asarray(ub, float)))
    res = milp(np.asarray(c, float), integrality=integrality, bounds=Bounds(
        [b[0] if b[0] is not None else -np.inf for b in (bounds or [(0, None)] * n)],
        [b[1] if b[1] is not None else np.inf for b in (bounds or [(0, None)] * n)],
    ), constraints=constraints or None)
    return {
        "success": bool(res.success), "status": int(res.status), "message": res.message,
        "x": res.x.tolist() if res.x is not None else None,
        "objective": float(res.fun) if res.fun is not None else None,
    }


def assignment_problem(cost_matrix: np.ndarray, maximize: bool = False) -> dict[str, Any]:
    """Linear sum assignment (Hungarian algorithm)."""
    c = -np.asarray(cost_matrix, float) if maximize else np.asarray(cost_matrix, float)
    r, col = linear_sum_assignment(c)
    return {
        "row_ind": r.tolist(), "col_ind": col.tolist(),
        "objective": float(np.asarray(cost_matrix, float)[r, col].sum()),
    }


def knapsack_dp(weights: Sequence[float], values: Sequence[float], capacity: float) -> dict[str, Any]:
    """0/1 knapsack via dynamic programming (integer weights/values scaled)."""
    w = np.round(np.asarray(weights, float) * 100).astype(int)
    v = np.asarray(values, float)
    cap = int(round(capacity * 100))
    if cap < 0 or w.min(initial=0) < 0:
        raise ValueError("capacity and weights must be non-negative")
    dp = np.zeros(cap + 1)
    keep = np.zeros((len(w), cap + 1), dtype=bool)
    for i, (wi, vi) in enumerate(zip(w, v)):
        if wi > cap:
            continue
        cand = dp[:-wi] + vi
        mask = cand > dp[wi:]
        dp[wi:][mask] = cand[mask]
        keep[i, wi:][mask] = True
    chosen = []
    k = cap
    for i in range(len(w) - 1, -1, -1):
        if keep[i, k]:
            chosen.append(i)
            k -= w[i]
    return {"value": float(dp[cap]), "chosen_indices": sorted(chosen), "capacity_used": (cap - k) / 100}


def pareto_front(points: np.ndarray, maximize: Sequence[bool] | None = None) -> np.ndarray:
    """Return indices of non-dominated rows (minimization by default)."""
    p = np.asarray(points, float)
    if maximize is None:
        maximize = [False] * p.shape[1]
    sign = np.array([-1.0 if m else 1.0 for m in maximize])
    q = p * sign
    keep = []
    for i in range(len(q)):
        dominated = np.all(q <= q[i], axis=1) & np.any(q < q[i], axis=1)
        if not dominated.any():
            keep.append(i)
    return np.asarray(keep, dtype=int)


def weighted_pareto_tradeoff(
    evaluate, *, weights: Sequence[float], n_steps: int = 21
) -> dict[str, Any]:
    """Scan weighted sums to approximate a Pareto front for a two-objective problem."""
    w1 = np.linspace(0, 1, n_steps)
    rows = []
    for a in w1:
        rows.append({"w1": float(a), "w2": float(1 - a), **evaluate(float(a), float(1 - a))})
    return {"tradeoff": rows}


def network_min_cost_flow(
    edges: list[tuple[str, str, int, int, float]], demand: dict[str, int]
) -> dict[str, Any]:
    """Min-cost flow with networkx.

    ``edges``: (u, v, capacity, weight_cents, cost). ``demand``: node -> net demand
    (positive = sink, negative = source).
    """
    import networkx as nx

    G = nx.DiGraph()
    for u, v, cap, weight, cost in edges:
        G.add_edge(u, v, capacity=cap, weight=int(weight), cost=float(cost))
    try:
        flow = nx.min_cost_flow(G, demand=demand, capacity="capacity", weight="weight")
        cost = nx.cost_of_flow(G, flow, weight="weight")
        return {"success": True, "flow": {f"{u}->{v}": f for u, row in flow.items() for v, f in row.items()}, "cost": float(cost)}
    except Exception as exc:
        return {"success": False, "error": str(exc)}
