import numpy as np
import pandas as pd

from mcm2.models import fit_model, regression_metrics, efficiency, selection_score
from mcm2.validation import (blocked_time_folds, blocked_cv, split_conformal_quantile,
                             split_conformal_intervals, conformal_report, residual_stratification,
                             three_state_verdict, group_conformal_quantiles)


def make_data(n=300, seed=0):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(n, 3))
    y = 1.5 * x[:, 0] - 0.7 * x[:, 1] + 0.2 * rng.normal(size=n)
    return x, y


def test_metrics_and_efficiency():
    y = np.array([1.0, 2.0, 3.0])
    p = np.array([1.1, 1.9, 3.0])
    m = regression_metrics(y, p)
    assert set(["r2", "rmse", "mae", "bias"]).issubset(m)
    assert abs(efficiency(0.5, 0.8) - 0.625) < 1e-12


def test_fit_mean_baseline_and_ridge():
    x, y = make_data()
    r0 = fit_model("mean", x[:200], y[:200], x[200:], y[200:])
    r1 = fit_model("ridge", x[:200], y[:200], x[200:], y[200:], alpha=1.0)
    assert r1.val_metrics["r2"] > r0.val_metrics["r2"]
    assert selection_score(r1, baseline_rmse=r0.val_metrics["rmse"]) >= 0


def test_blocked_time_folds_are_chronological():
    folds = blocked_time_folds(100, n_folds=4)
    for tr, va in folds:
        assert tr.max() < va.min()


def test_blocked_cv_runs():
    from sklearn.linear_model import Ridge
    x, y = make_data(120)
    out = blocked_cv(lambda: Ridge(alpha=1.0), x, y, n_folds=3)
    assert out["n_folds"] == 3
    assert out["mean"] < 1.0


def test_conformal_interval_coverage():
    rng = np.random.default_rng(0)
    y_cal = rng.normal(size=1000)
    p_cal = y_cal + rng.normal(0, 0.5, size=1000)
    y_test = rng.normal(size=500)
    p_test = y_test + rng.normal(0, 0.5, size=500)
    out = split_conformal_intervals(y_cal, p_cal, p_test, alpha=0.1)
    rep = conformal_report(y_test, out["lower"], out["upper"], alpha=0.1)
    assert 0.85 <= rep["empirical_coverage"] <= 0.95
    assert rep["mean_width"] > 0


def test_group_conformal_quantiles():
    rng = np.random.default_rng(0)
    res = rng.normal(0, 1, 300)
    groups = np.array(["a"] * 150 + ["b"] * 150)
    q = group_conformal_quantiles(res, groups, alpha=0.1, min_group_size=30)
    assert set(q) == {"a", "b"}


def test_residual_stratification_and_verdict():
    y = np.array([1.0, 2.0, 3.0, 4.0])
    p = y + np.array([0.1, -0.1, 0.2, -0.2])
    df = residual_stratification(y, p, np.array([0, 0, 1, 1]))
    assert len(df) == 2
    assert three_state_verdict("x", 0.95, 0.9).verdict == "PASS"
    assert three_state_verdict("x", 0.85, 0.9).verdict == "CONDITIONAL_PASS"
    assert three_state_verdict("x", 0.5, 0.9).verdict == "FAIL"
