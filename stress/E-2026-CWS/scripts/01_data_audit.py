#!/usr/bin/env python3
"""E-2026-CWS Task (a): data audit, fill detection, thermodynamic consistency, totals."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from common import (DATA, OUT, TARGET, clean, constants, fill_mask, load_all, resource_total,
                    save_csv, save_json)

from mcm2.core import Experiment, sha256_file
from mcm2.data import audit_dataframe, thermodynamic_consistency


def main() -> int:
    tables = load_all()
    const = constants()
    result: dict = {"constants": const, "tables": {}, "fill_analysis": {}, "thermodynamics": {}, "totals": {}}
    OUT.mkdir(parents=True, exist_ok=True)

    with Experiment("e2026cws-01-data-audit", OUT / "runs" / "01_data_audit",
                    config={"task": "a", "fill_rule": "q==0 & rh==0 & 180<T<340"},
                    inputs=[DATA / "observations_2019-2022.csv", DATA / "observations_2023.csv",
                            DATA / "simulation_2015-2018.csv"]) as exp:
        for name, df in tables.items():
            rep = audit_dataframe(df, ranges={"rel_humidity_pct": (0, 150),
                                              "air_temp_K": (180, 340),
                                              "specific_humidity_kgkg": (0, 0.1),
                                              TARGET: (0, None)})
            fill = fill_mask(df)
            df = df.assign(_fill=fill)
            info = {
                "rows": int(len(df)),
                "columns": int(df.shape[1]),
                "missing_total": int(df.isna().sum().sum()),
                "fill_rows": int(fill.sum()),
                "fill_pct": float(100 * fill.mean()),
                "fill_by_year": {str(k): int(v) for k, v in df[fill].groupby("year").size().items()},
                "fill_by_station": {str(k): int(v) for k, v in df[fill].groupby("station_id").size().items()},
                "fill_by_level": {str(k): int(v) for k, v in df[fill].groupby("pressure_hpa").size().items()},
                "fill_by_month": {str(k): int(v) for k, v in pd.to_datetime(df.loc[fill, "datetime_utc"]).dt.month.value_counts().sort_index().items()},
                "qc_zero_pct": float(100 * (df[TARGET] == 0).mean()),
                "qc_negative": int((df[TARGET] < 0).sum()),
                "rh_gt_100_pct": float(100 * (df["rel_humidity_pct"] > 100).mean()),
                "q_zero_but_rh_pos": int(((df["specific_humidity_kgkg"] == 0) & (df["rel_humidity_pct"] != 0)).sum()),
                "audit": rep.to_dict(),
            }
            result["tables"][name] = info

        # thermodynamic consistency on non-fill rows
        real = tables["real"][~fill_mask(tables["real"])]
        hold = tables["hold"][~fill_mask(tables["hold"])]
        sim = tables["sim"][~fill_mask(tables["sim"])]
        for name, df in [("real", real), ("hold", hold), ("sim", sim)]:
            t = df["air_temp_K"].to_numpy(float)
            q = df["specific_humidity_kgkg"].to_numpy(float)
            p = df["pressure_hpa"].to_numpy(float) * 100.0
            rh = df["rel_humidity_pct"].to_numpy(float)
            result["thermodynamics"][name] = thermodynamic_consistency(t, q, p, rh, rh_tol_pct=1.0)

        # fill treatment effect on direct total (all rows vs drop fill vs drop fill + impute 0)
        for name, df in [("real_2019_2022", tables["real"]), ("hold_2023", tables["hold"])]:
            tot_all = resource_total(df)
            clean_df = df[~fill_mask(df)].copy()
            # rebuild a complete grid with fill rows retained (qc stays 0 in the data)
            tmp = df.copy()
            tmp.loc[fill_mask(tmp), TARGET] = 0.0
            tot_zeroimputed = resource_total(tmp)
            years = pd.to_datetime(pd.unique(df["datetime_utc"])).year.to_numpy()
            annual = {}
            for y in sorted(set(years)):
                annual[int(y)] = {
                    "all_rows_m3": float(tot_all[years == y].sum()),
                    "fill_zero_m3": float(tot_zeroimputed[years == y].sum()),
                    "fill_rows_contribution_m3": float((tot_all - tot_zeroimputed)[years == y].sum()),
                }
            result["totals"][name] = {
                "annual": annual,
                "same_whether_fill_kept_or_zeroed": bool(np.allclose(tot_all, tot_zeroimputed)),
                "note": "Fill rows already carry qc=0; direct totals are unchanged. Treatment effect is on model estimands and sampling distribution, not on the sum.",
            }
            pd.DataFrame([{"year": y, **v} for y, v in annual.items()]).to_csv(OUT / f"annual_observed_totals_{name}.csv", index=False)

        # save cleaned tables for downstream scripts
        for name, df in tables.items():
            clean(df).to_parquet(OUT / f"{name}_clean.parquet", index=False)

        exp.metrics = {
            "real_fill_pct": result["tables"]["real"]["fill_pct"],
            "hold_fill_pct": result["tables"]["hold"]["fill_pct"],
            "sim_fill_pct": result["tables"]["sim"]["fill_pct"],
            "real_rh_inconsistent_gt_1pct": result["thermodynamics"]["real"]["inconsistent_gt_tol"],
            "real_rh_mae": result["thermodynamics"]["real"]["rh_error_mae"],
        }
        exp.record_output(OUT / "data_audit.json")
        exp.verdict = "PASS"

    save_json(result, OUT / "data_audit.json")

    # markdown summary
    lines = ["# E-2026-CWS 数据审计报告", ""]
    lines.append("## 1. 规模与填充值\n")
    lines.append("| 表 | 行数 | 零填充行 | 占比 | qc=0 比例 | RH>100% 比例 |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for name, info in result["tables"].items():
        lines.append(f"| {name} | {info['rows']} | {info['fill_rows']} | {info['fill_pct']:.3f}% | {info['qc_zero_pct']:.2f}% | {info['rh_gt_100_pct']:.2f}% |")
    lines += ["", "## 2. 热力学一致性（非填充行）", "", "| 表 | n | RH 误差 MAE | 最大绝对误差 | >1% 不一致 | q>qs | 过饱和 |", "|---|---:|---:|---:|---:|---:|---:|"]
    for name, t in result["thermodynamics"].items():
        lines.append(f"| {name} | {t['n']} | {t['rh_error_mae']:.4f}% | {t['rh_error_max_abs']:.3f}% | {t['inconsistent_gt_tol']} | {t['q_above_qs']} | {t['supersaturated']} |")
    lines += ["", "## 3. 填充值处理对区域总量的影响", ""]
    for name, t in result["totals"].items():
        lines.append(f"- {name}: 保留与置零结果一致 = {t['same_whether_fill_kept_or_zeroed']}；{t['note']}")
    (OUT / "data_audit.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ["tables", "thermodynamics"]}, ensure_ascii=False, indent=2)[:3000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
