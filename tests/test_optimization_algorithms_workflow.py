import numpy as np

from mcm2.optimization import solve_lp, knapsack_dp, assignment_problem, pareto_front
from mcm2.algorithms import (genetic_algorithm, monte_carlo_integrate, numerical_integral,
                             numerical_derivative, greedy_set_cover)
from mcm2.applied import entropy_weights, topsis, ahp_weights, queueing_mm1, markov_stationary
from mcm2.workflow import validate_dag, parallel_layers


def test_lp_simple():
    # min -x - y s.t. x + 2y <= 4, 3x + y <= 6, x,y >= 0 -> optimum x=1.6? check by vertices
    res = solve_lp([-1, -1], A_ub=[[1, 2], [3, 1]], b_ub=[4, 6], bounds=[(0, None), (0, None)])
    assert res["success"]
    assert abs(res["objective"] - (-2.8)) < 1e-6


def test_knapsack_dp():
    out = knapsack_dp([1, 3, 4], [15, 30, 40], 4)
    assert abs(out["value"] - 45) < 1e-9
    assert out["chosen_indices"] == [0, 1]


def test_assignment_and_pareto():
    out = assignment_problem(np.array([[1, 2], [2, 1]]))
    assert out["objective"] == 2
    pts = np.array([[1, 3], [2, 2], [3, 1], [2.5, 2.5]])
    idx = pareto_front(pts)
    assert 3 not in idx.tolist()


def test_genetic_algorithm_finds_minimum():
    out = genetic_algorithm(lambda x: float((x[0] - 1) ** 2 + (x[1] + 2) ** 2), [(-5, 5), (-5, 5)],
                            pop_size=30, generations=40, seed=0)
    assert abs(out["x"][0] - 1) < 0.5 and abs(out["x"][1] + 2) < 0.5


def test_numerical_calculus():
    assert abs(numerical_integral(lambda x: x ** 2, 0, 1)["value"] - 1 / 3) < 1e-6
    assert abs(numerical_derivative(lambda x: x ** 2, 2.0) - 4.0) < 1e-5
    mc = monte_carlo_integrate(lambda x: x[:, 0] ** 2, 0, 1, n=20000, seed=0)
    assert abs(mc["estimate"] - 1 / 3) < 0.03


def test_set_cover():
    out = greedy_set_cover({1, 2, 3, 4}, {"a": {1, 2}, "b": {2, 3, 4}, "c": {1}})
    assert out["covered"] == 4


def test_entropy_topsis_ahp_queueing_markov():
    X = np.array([[1, 10], [2, 20], [3, 30]], dtype=float)
    ew = entropy_weights(X, benefit=[True, True])
    assert abs(sum(ew["weights"]) - 1) < 1e-9
    ts = topsis(X, ew["weights"], benefit=[True, True])
    assert len(ts["scores"]) == 3
    ahp = ahp_weights(np.array([[1, 2], [0.5, 1]]))
    assert ahp["consistent"]
    q = queueing_mm1(2, 3)
    assert q["stable"] == 1.0 and abs(q["rho"] - 2 / 3) < 1e-9
    mk = markov_stationary(np.array([[0.9, 0.1], [0.5, 0.5]]))
    assert abs(sum(mk["stationary"]) - 1) < 1e-9


def test_workflow_dag():
    order = validate_dag()
    assert order[0] in {"T1_problem", "T2_literature", "T3_data_audit"}
    assert order[-1] == "T12_final_qa"
    layers = parallel_layers()
    assert any(len(layer) >= 2 for layer in layers)
