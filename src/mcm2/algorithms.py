"""Classic algorithms: metaheuristics, DP, numerical calculus, Monte Carlo."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from typing import Any, Callable, Sequence

import numpy as np


def genetic_algorithm(
    fitness: Callable[[np.ndarray], float],
    bounds: Sequence[tuple[float, float]],
    *,
    pop_size: int = 60,
    generations: int = 200,
    crossover_rate: float = 0.8,
    mutation_rate: float = 0.1,
    seed: int = 42,
    maximize: bool = False,
) -> dict[str, Any]:
    """Real-valued GA with tournament selection, BLX crossover and Gaussian mutation."""
    rng = np.random.default_rng(seed)
    lo = np.array([b[0] for b in bounds], float)
    hi = np.array([b[1] for b in bounds], float)
    pop = rng.uniform(lo, hi, size=(pop_size, len(bounds)))
    sign = -1.0 if maximize else 1.0

    def score(x):
        return sign * float(fitness(x))

    fit = np.array([score(x) for x in pop])
    for _ in range(generations):
        # tournament
        i1 = rng.integers(0, pop_size, pop_size); i2 = rng.integers(0, pop_size, pop_size)
        winners = np.where(fit[i1] <= fit[i2], i1, i2)
        parents = pop[winners]
        children = parents.copy()
        for i in range(0, pop_size, 2):
            if i + 1 < pop_size and rng.random() < crossover_rate:
                a, b = parents[i], parents[i + 1]
                alpha = rng.uniform(-0.1, 1.1, size=a.shape)
                children[i] = alpha * a + (1 - alpha) * b
                children[i + 1] = alpha * b + (1 - alpha) * a
        mut = rng.random(children.shape) < mutation_rate
        children = np.where(mut, children + rng.normal(0, 0.1 * (hi - lo), children.shape), children)
        children = np.clip(children, lo, hi)
        pop = np.vstack([parents, children])[:pop_size]
        fit = np.array([score(x) for x in pop])
    best_idx = int(np.argmin(fit))
    return {"x": pop[best_idx].tolist(), "fitness": float(sign * fit[best_idx]),
            "history_best": float(sign * fit.min()), "generations": generations,
            "pop_size": pop_size}


def particle_swarm(
    fitness: Callable[[np.ndarray], float],
    bounds: Sequence[tuple[float, float]],
    *,
    n_particles: int = 40,
    iterations: int = 200,
    inertia: float = 0.72,
    c1: float = 1.49,
    c2: float = 1.49,
    seed: int = 42,
    maximize: bool = False,
) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    lo = np.array([b[0] for b in bounds], float)
    hi = np.array([b[1] for b in bounds], float)
    x = rng.uniform(lo, hi, size=(n_particles, len(bounds)))
    v = np.zeros_like(x)
    sign = -1.0 if maximize else 1.0

    def score(z):
        return sign * float(fitness(z))

    pbest = x.copy(); pbest_val = np.array([score(z) for z in x])
    gbest = x[int(np.argmin(pbest_val))].copy(); gbest_val = pbest_val.min()
    for _ in range(iterations):
        r1 = rng.random(x.shape); r2 = rng.random(x.shape)
        v = inertia * v + c1 * r1 * (pbest - x) + c2 * r2 * (gbest - x)
        x = np.clip(x + v, lo, hi)
        vals = np.array([score(z) for z in x])
        better = vals < pbest_val
        pbest[better] = x[better]; pbest_val[better] = vals[better]
        if pbest_val.min() < gbest_val:
            j = int(np.argmin(pbest_val)); gbest = pbest[j].copy(); gbest_val = pbest_val[j]
    return {"x": gbest.tolist(), "fitness": float(sign * gbest_val), "iterations": iterations}


def simulated_annealing(
    fitness: Callable[[np.ndarray], float],
    x0: np.ndarray,
    *,
    step_size: float = 0.1,
    t0: float = 1.0,
    alpha: float = 0.995,
    iterations: int = 1000,
    bounds: Sequence[tuple[float, float]] | None = None,
    seed: int = 42,
    maximize: bool = False,
) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    x = np.asarray(x0, float).copy()
    sign = -1.0 if maximize else 1.0
    cur = sign * float(fitness(x)); best = cur; best_x = x.copy()
    t = t0
    history = []
    for i in range(iterations):
        cand = x + rng.normal(0, step_size, size=x.shape)
        if bounds is not None:
            lo = np.array([b[0] for b in bounds]); hi = np.array([b[1] for b in bounds])
            cand = np.clip(cand, lo, hi)
        val = sign * float(fitness(cand))
        if val < cur or rng.random() < np.exp(-(val - cur) / max(t, 1e-12)):
            x, cur = cand, val
            if cur < best:
                best, best_x = cur, x.copy()
        t *= alpha
        if i % max(1, iterations // 50) == 0:
            history.append(float(sign * best))
    return {"x": best_x.tolist(), "fitness": float(sign * best), "iterations": iterations,
            "history_best": history}


def bayesian_optimization(
    objective: Callable[[dict[str, float]], float],
    search_space: dict[str, tuple[float, float]],
    *,
    n_trials: int = 50,
    direction: str = "minimize",
    seed: int = 42,
) -> dict[str, Any]:
    """Optuna-based Bayesian optimization (TPE). Returns best params/value."""
    try:
        import optuna
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("optuna not installed") from exc
    optuna.logging.set_verbosity(optuna.logging.WARNING)

    def _obj(trial):
        params = {k: trial.suggest_float(k, lo, hi) for k, (lo, hi) in search_space.items()}
        return float(objective(params))

    study = optuna.create_study(direction=direction, sampler=optuna.samplers.TPESampler(seed=seed))
    study.optimize(_obj, n_trials=n_trials)
    return {"best_params": study.best_params, "best_value": float(study.best_value), "n_trials": n_trials}


def monte_carlo_integrate(
    f: Callable[[np.ndarray], np.ndarray],
    low: float,
    high: float,
    *,
    n: int = 100_000,
    dim: int = 1,
    seed: int = 42,
) -> dict[str, float]:
    """Monte Carlo estimate of the integral over a hyper-rectangle."""
    rng = np.random.default_rng(seed)
    x = rng.uniform(low, high, size=(n, dim))
    vals = np.asarray(f(x), float)
    vol = (high - low) ** dim
    est = float(vol * np.mean(vals))
    se = float(vol * np.std(vals, ddof=1) / np.sqrt(n))
    return {"estimate": est, "standard_error": se, "ci_low": est - 1.96 * se, "ci_high": est + 1.96 * se, "n": n}


def numerical_integral(f, a: float, b: float, *, method: str = "quad") -> dict[str, float]:
    """Numerical integration with scipy.integrate (quad/simpson/trapezoid)."""
    from scipy import integrate
    if method == "quad":
        val, err = integrate.quad(f, a, b)
        return {"value": float(val), "error_estimate": float(err), "method": "quad"}
    x = np.linspace(a, b, 2001)
    y = np.asarray(f(x), float)
    if method == "simpson":
        return {"value": float(integrate.simpson(y, x=x)), "method": "simpson"}
    return {"value": float(np.trapezoid(y, x)), "method": "trapezoid"}


def numerical_derivative(f, x: float, *, h: float = 1e-5, method: str = "central") -> float:
    """Finite-difference derivative at ``x``."""
    if method == "forward":
        return float((f(x + h) - f(x)) / h)
    if method == "backward":
        return float((f(x) - f(x - h)) / h)
    return float((f(x + h) - f(x - h)) / (2 * h))


def greedy_set_cover(universe: set, sets: dict[str, set]) -> dict[str, Any]:
    """Greedy set cover (approximation)."""
    remaining = set(universe)
    chosen = []
    while remaining:
        best = max(sets, key=lambda k: len(sets[k] & remaining), default=None)
        if best is None or not (sets[best] & remaining):
            break
        chosen.append(best)
        remaining -= sets[best]
    return {"chosen": chosen, "covered": len(universe) - len(remaining), "uncovered": sorted(remaining)}


def parallel_map(func: Callable[[Any], Any], items: Sequence[Any], *, max_workers: int = 4) -> list[Any]:
    """Process-pool map preserving order; falls back to serial on failure."""
    try:
        with ProcessPoolExecutor(max_workers=max_workers) as pool:
            return list(pool.map(func, items))
    except Exception:
        return [func(x) for x in items]
