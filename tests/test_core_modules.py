import numpy as np
import pandas as pd
import pytest

from mcm2.data import audit_dataframe, block_bootstrap_indices, detect_fill_values, thermodynamic_consistency
from mcm2.stats import bootstrap_statistic, descriptive_table, effect_size_cohens_d
from mcm2.report import NumberLedger, audit_tex


def test_audit_dataframe_detects_duplicates_and_missing():
    df = pd.DataFrame({"a": [1, 2, 2, np.nan], "b": ["x", "y", "y", "z"]})
    rep = audit_dataframe(df, id_columns=["a", "b"])
    d = rep.to_dict()
    assert d["rows"] == 4
    assert any(c["name"] == "a" and c["missing"] == 1 for c in d["columns_audit"])
    assert any(i["type"] == "duplicate_rows" for i in d["issues"])


def test_detect_fill_values_requires_normal_temperature():
    df = pd.DataFrame({
        "q": [0.0, 0.0, 0.0],
        "rh": [0.0, 0.0, 10.0],
        "T": [260.0, 400.0, 260.0],
    })
    mask = detect_fill_values(df, {"q": 0.0, "rh": 0.0}, require_normal={"T": (180, 340)})
    assert mask.tolist() == [True, False, False]


def test_thermodynamic_consistency_roundtrip():
    t = np.array([260.0, 280.0])
    p = np.array([60000.0, 50000.0])
    es = 611.2 * np.exp(17.67 * (t - 273.15) / (t - 273.15 + 243.5))
    q = 0.8 * 0.622 * es / p
    e = q * p / (0.622 + 0.378 * q)
    rh = 100 * e / es
    out = thermodynamic_consistency(t, q, p, rh)
    assert out["inconsistent_gt_tol"] == 0
    assert out["rh_error_mae"] < 1e-6


def test_block_bootstrap_shapes_and_coverage():
    idx = block_bootstrap_indices(100, 5, 10, seed=0)
    assert idx.shape == (5, 100)
    assert idx.min() >= 0 and idx.max() < 100


def test_bootstrap_ci_brackets_mean():
    rng = np.random.default_rng(0)
    x = rng.normal(5, 1, 200)
    res = bootstrap_statistic(x, np.mean, n_boot=300, block_size=10, seed=1)
    assert res.ci_low < res.estimate < res.ci_high
    assert res.se > 0


def test_descriptive_table_and_effect_size():
    df = pd.DataFrame({"x": [1.0, 2.0, 3.0, 4.0]})
    tab = descriptive_table(df)
    assert tab.loc[0, "n"] == 4
    assert abs(effect_size_cohens_d([2, 3, 4], [1, 2, 3])) > 0


def test_number_ledger_and_audit(tmp_path):
    ledger = NumberLedger()
    ledger.add("alphaValue", 1.23456, digits=2)
    tex = tmp_path / "numbers.tex"
    ledger.save_tex(tex)
    main = tmp_path / "main.tex"
    main.write_text("\\documentclass{article}\\begin{document}\\input{numbers.tex} Value \\alphaValue. \\end{document}", encoding="utf-8")
    rep = audit_tex(main, ledger=ledger)
    assert "alphaValue" in tex.read_text()
    assert "alphaValue" not in [f["detail"] for f in rep["findings"] if f["code"] == "ledger_macro_missing"]
