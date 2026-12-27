"""Applied modeling helpers used across model families."""
from __future__ import annotations

from typing import Any, Callable, Sequence

import numpy as np
from scipy import integrate, optimize, stats


def solve_ode(rhs: Callable[[float, np.ndarray], np.ndarray], t_eval: Sequence[float],
              y0: Sequence[float], *, rtol: float = 1e-6, atol: float = 1e-8) -> dict[str, Any]:
    """Solve an initial-value ODE system with scipy solve_ivp (RK45)."""
    t0, t1 = float(min(t_eval)), float(max(t_eval))
    sol = integrate.solve_ivp(rhs, (t0, t1), y0, t_eval=np.asarray(t_eval, float),
                              method="RK45", rtol=rtol, atol=atol)
    return {"success": bool(sol.success), "message": sol.message, "t": sol.t.tolist(),
            "y": sol.y.tolist() if sol.y.size else [], "n_steps": int(sol.t.size)}


def fit_ode_parameters(rhs_factory: Callable[[np.ndarray], Callable], t: np.ndarray, y_obs: np.ndarray,
                       y0: np.ndarray, p0: Sequence[float], bounds: tuple[Sequence[float], Sequence[float]] | None = None) -> dict[str, Any]:
    """Least-squares parameter fitting for an ODE system."""
    t = np.asarray(t, float); y_obs = np.asarray(y_obs, float)

    def residual(p):
        sol = integrate.solve_ivp(rhs_factory(p), (t[0], t[-1]), y0, t_eval=t, method="RK45", rtol=1e-5, atol=1e-7)
        if not sol.success or sol.y.shape[1] != len(t):
            return np.full(y_obs.size, 1e6)
        return (sol.y - y_obs).ravel()

    res = optimize.least_squares(residual, x0=np.asarray(p0, float), bounds=bounds if bounds else (-np.inf, np.inf))
    return {"success": bool(res.success), "params": res.x.tolist(), "cost": float(res.cost),
            "message": res.message}


def entropy_weights(matrix: np.ndarray, *, benefit: Sequence[bool] | None = None) -> dict[str, Any]:
    """Entropy weight method for an (n_samples, n_criteria) matrix."""
    X = np.asarray(matrix, float)
    n, m = X.shape
    benefit = list(benefit) if benefit is not None else [True] * m
    Z = np.empty_like(X)
    for j in range(m):
        col = X[:, j]
        lo, hi = col.min(), col.max()
        if hi - lo < 1e-12:
            Z[:, j] = 1.0
        elif benefit[j]:
            Z[:, j] = (col - lo) / (hi - lo)
        else:
            Z[:, j] = (hi - col) / (hi - lo)
    Z = Z + 1e-12
    p = Z / Z.sum(axis=0, keepdims=True)
    e = -(p * np.log(p)).sum(axis=0) / np.log(n)
    d = 1 - e
    w = d / d.sum() if d.sum() > 0 else np.full(m, 1 / m)
    return {"weights": w.tolist(), "entropy": e.tolist(), "normalized": Z.tolist()}


def topsis(matrix: np.ndarray, weights: Sequence[float], *, benefit: Sequence[bool] | None = None) -> dict[str, Any]:
    """TOPSIS ranking with vector normalization."""
    X = np.asarray(matrix, float)
    w = np.asarray(weights, float); w = w / w.sum()
    benefit = list(benefit) if benefit is not None else [True] * X.shape[1]
    norm = np.sqrt((X ** 2).sum(axis=0, keepdims=True))
    R = X / np.where(norm == 0, 1, norm) * w
    ideal_best = np.array([R[:, j].max() if benefit[j] else R[:, j].min() for j in range(X.shape[1])])
    ideal_worst = np.array([R[:, j].min() if benefit[j] else R[:, j].max() for j in range(X.shape[1])])
    d_best = np.sqrt(((R - ideal_best) ** 2).sum(axis=1))
    d_worst = np.sqrt(((R - ideal_worst) ** 2).sum(axis=1))
    score = d_worst / np.where(d_best + d_worst == 0, 1, d_best + d_worst)
    return {"scores": score.tolist(), "rank": (np.argsort(-score) + 1).tolist(),
            "d_best": d_best.tolist(), "d_worst": d_worst.tolist()}


def ahp_weights(pairwise: np.ndarray) -> dict[str, Any]:
    """AHP principal-eigenvector weights with consistency ratio."""
    A = np.asarray(pairwise, float)
    vals, vecs = np.linalg.eig(A)
    idx = int(np.argmax(vals.real))
    lam = float(vals[idx].real)
    w = np.abs(vecs[:, idx].real); w = w / w.sum()
    n = A.shape[0]
    ri_table = {1: 0.0, 2: 0.0, 3: 0.58, 4: 0.90, 5: 1.12, 6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45}
    ci = (lam - n) / max(n - 1, 1)
    ri = ri_table.get(n, 1.45)
    return {"weights": w.tolist(), "lambda_max": lam, "CI": float(ci), "CR": float(ci / ri if ri else 0.0),
            "consistent": bool(ci / ri < 0.1) if ri else True}


def queueing_mm1(lam: float, mu: float) -> dict[str, float]:
    """M/M/1 steady-state metrics (lam < mu)."""
    if lam >= mu:
        return {"stable": 0.0, "rho": float(lam / mu)}
    rho = lam / mu
    return {"stable": 1.0, "rho": rho, "L": lam / (mu - lam), "Lq": lam ** 2 / (mu * (mu - lam)),
            "W": 1 / (mu - lam), "Wq": lam / (mu * (mu - lam))}


def markov_stationary(P: np.ndarray) -> dict[str, Any]:
    """Stationary distribution of a discrete-time Markov chain."""
    P = np.asarray(P, float)
    n = P.shape[0]
    A = P.T - np.eye(n)
    A[-1] = np.ones(n)
    b = np.zeros(n); b[-1] = 1
    pi = np.linalg.solve(A, b)
    pi = np.clip(pi, 0, None); pi = pi / pi.sum()
    return {"stationary": pi.tolist(), "residual": float(np.abs(pi @ P - pi).max())}


def zero_sum_game_value(payoff: np.ndarray) -> dict[str, Any]:
    """Value and mixed strategies of a two-player zero-sum game via LP."""
    A = np.asarray(payoff, float)
    m, n = A.shape
    # row player maximizes: min v s.t. A^T p >= v, sum p = 1
    c = np.zeros(m + 1); c[-1] = -1.0
    A_ub = np.hstack([-A.T, np.ones((n, 1))])
    b_ub = np.zeros(n)
    A_eq = np.zeros((1, m + 1)); A_eq[0, :m] = 1
    b_eq = np.array([1.0])
    bounds = [(0, None)] * m + [(None, None)]
    res = optimize.linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if not res.success:
        return {"success": False, "message": res.message}
    return {"success": True, "value": float(res.x[-1]), "row_strategy": res.x[:m].tolist()}


def idw_interpolate(x_obs: np.ndarray, y_obs: np.ndarray, z_obs: np.ndarray,
                    x_grid: np.ndarray, y_grid: np.ndarray, *, power: float = 2.0,
                    k: int | None = None) -> np.ndarray:
    """Inverse-distance-weighted interpolation on a 2-D grid."""
    xo, yo, zo = np.asarray(x_obs, float), np.asarray(y_obs, float), np.asarray(z_obs, float)
    X, Y = np.meshgrid(x_grid, y_grid)
    pts = np.column_stack([X.ravel(), Y.ravel()])
    d = np.sqrt((pts[:, None, 0] - xo[None, :]) ** 2 + (pts[:, None, 1] - yo[None, :]) ** 2)
    d = np.maximum(d, 1e-9)
    if k is not None and k < len(xo):
        idx = np.argpartition(d, k, axis=1)[:, :k]
        w = 1.0 / d[np.arange(len(pts))[:, None], idx] ** power
        val = (w * zo[idx]).sum(axis=1) / w.sum(axis=1)
    else:
        w = 1.0 / d ** power
        val = (w * zo[None, :]).sum(axis=1) / w.sum(axis=1)
    return val.reshape(len(y_grid), len(x_grid))


def conjugate_normal_update(prior_mu: float, prior_var: float, data: np.ndarray) -> dict[str, float]:
    """Normal-normal conjugate update."""
    x = np.asarray(data, float); n = len(x)
    post_var = 1.0 / (1.0 / prior_var + n / max(np.var(x, ddof=1), 1e-12))
    post_mu = post_var * (prior_mu / prior_var + x.sum() / max(np.var(x, ddof=1), 1e-12))
    return {"posterior_mean": float(post_mu), "posterior_var": float(post_var), "n": n}


def p_value_from_permutation(a: np.ndarray, b: np.ndarray, *, n_perm: int = 2000, seed: int = 42) -> float:
    """Two-sided permutation test for a difference in means."""
    a = np.asarray(a, float); b = np.asarray(b, float)
    obs = abs(a.mean() - b.mean())
    rng = np.random.default_rng(seed)
    pool = np.concatenate([a, b]); n = len(a)
    cnt = 0
    for _ in range(n_perm):
        p = rng.permutation(pool)
        if abs(p[:n].mean() - p[n:].mean()) >= obs:
            cnt += 1
    return float((cnt + 1) / (n_perm + 1))
