#!/usr/bin/env python3
"""Static QA for the E-2026-CWS paper and deliverables."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from common import DATA, FIG, OUT, PAPER, ROOT, VAL, save_json

from mcm2.report import NumberLedger, audit_tex

REQUIRED = {
    "data_audit": OUT / "data_audit.json",
    "fidelity": OUT / "fidelity_by_variable.csv",
    "simulator_audit": OUT / "simulator_audit.json",
    "model_competition": OUT / "model_competition.csv",
    "bootstrap_ci": OUT / "bootstrap_ci.json",
    "region_totals": OUT / "region_totals.json",
    "budget_decision": OUT / "budget_decision.json",
    "mix_arms": OUT / "mix_arms.csv",
    "nonneg": OUT / "nonneg_constraint.json",
    "verdicts": VAL / "verdicts.json",
    "total_error": VAL / "total_error.json",
    "conformal": VAL / "conformal.csv",
    "paper_tex": PAPER / "main.tex",
    "paper_pdf": PAPER / "main.pdf",
    "paper_bib": PAPER / "references.bib",
    "paper_numbers": PAPER / "numbers.tex",
}


def main() -> int:
    findings = []
    for name, path in REQUIRED.items():
        findings.append({"check": f"exists:{name}", "level": "pass" if path.exists() else "fail",
                         "detail": str(path), "bytes": path.stat().st_size if path.exists() else 0})

    ledger = NumberLedger(values=json.loads((PAPER / "numbers.json").read_text(encoding="utf-8"))["values"],
                          metadata=json.loads((PAPER / "numbers.json").read_text(encoding="utf-8"))["metadata"])
    tex_audit = audit_tex(PAPER / "main.tex", ledger=ledger, bib_path=PAPER / "references.bib")
    findings.append({"check": "tex_audit_status", "level": "pass" if tex_audit["status"] != "FAIL" else "fail",
                     "detail": tex_audit["status"], "n_citations": tex_audit["n_citations"], "n_macros": tex_audit["n_macros"]})
    for f in tex_audit["findings"]:
        if f["level"] == "fail":
            findings.append({"check": f["code"], "level": "fail", "detail": f["detail"]})

    # independent re-computation of a few key numbers from artifacts
    comp = json.loads((OUT / "best_model.json").read_text(encoding="utf-8"))["best"]
    budget = json.loads((OUT / "budget_decision.json").read_text(encoding="utf-8"))
    total = json.loads((VAL / "total_error.json").read_text(encoding="utf-8"))
    checks = [
        ("holdout_r2_matches", abs(ledger.values["holdRsq"] - comp["holdout_r2"]) < 5e-5,
         f"{ledger.values['holdRsq']} vs {comp['holdout_r2']}"),
        ("delta_matches", abs(ledger.values["deltaMix"] - budget["delta"]) < 1e-4,
         f"{ledger.values['deltaMix']} vs {budget['delta']}"),
        ("total_rmse_matches", abs(ledger.values["totalRelRmsePct"] - total["relative_rmse_to_mean"] * 100) < 0.05,
         f"{ledger.values['totalRelRmsePct']} vs {total['relative_rmse_to_mean']*100}"),
        ("rho_star_matches", abs(ledger.values["rhoStar"] - budget["rho_star"]) < 5e-4,
         f"{ledger.values['rhoStar']} vs {budget['rho_star']}"),
    ]
    for name, ok, detail in checks:
        findings.append({"check": name, "level": "pass" if ok else "fail", "detail": detail})

    verdicts = json.loads((VAL / "verdicts.json").read_text(encoding="utf-8"))
    counts = {}
    for v in verdicts:
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    findings.append({"check": "validation_verdicts", "level": "pass",
                     "detail": json.dumps(counts, ensure_ascii=False)})

    # figures referenced exist
    import re
    tex = (PAPER / "main.tex").read_text(encoding="utf-8")
    figs = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tex)
    missing = [f for f in figs if not ((PAPER.parent / "figures" / f).exists() or (PAPER / f).exists())]
    findings.append({"check": "figures_exist", "level": "pass" if not missing else "fail",
                     "detail": f"{len(figs)} figures, missing={missing}"})

    status = "PASS" if not any(f["level"] == "fail" for f in findings) else "FAIL"
    report = {
        "status": status,
        "paper_pdf_sha256": hashlib.sha256((PAPER / "main.pdf").read_bytes()).hexdigest() if (PAPER / "main.pdf").exists() else None,
        "tex_audit": tex_audit,
        "verdict_counts": counts,
        "findings": findings,
        "not_run": ["E2E UI", "pytest quality gates (user runs)", "multi-year holdout", "variogram on 3x3 grid"],
    }
    (ROOT / "qa").mkdir(parents=True, exist_ok=True)
    save_json(report, ROOT / "qa" / "qa_report.json")
    lines = [f"# E-2026-CWS QA Report — {status}", "",
             f"- paper: `paper/main.pdf` sha256 `{report['paper_pdf_sha256']}`",
             f"- tex audit: {tex_audit['status']} (citations={tex_audit['n_citations']}, macros={tex_audit['n_macros']})",
             f"- verdict counts: {counts}", "", "## Findings", ""]
    for f in findings:
        lines.append(f"- [{f['level']}] {f['check']}: {f['detail']}")
    (ROOT / "qa" / "qa_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
