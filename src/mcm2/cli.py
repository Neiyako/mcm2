"""Command-line entry point for MCM 2.0 utilities."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import __version__
from .data import audit_dataframe, load_csv
from .report import NumberLedger, audit_tex
from .workflow import to_json as workflow_json


def _cmd_version(_: argparse.Namespace) -> int:
    print(f"mcm2 {__version__}")
    return 0


def _cmd_audit(args: argparse.Namespace) -> int:
    df = load_csv(args.path)
    rep = audit_dataframe(df)
    out = rep.to_dict()
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if args.out:
        Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


def _cmd_workflow(args: argparse.Namespace) -> int:
    data = workflow_json()
    text = json.dumps(data, ensure_ascii=False, indent=2)
    print(text)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    return 0


def _cmd_paper_audit(args: argparse.Namespace) -> int:
    ledger = None
    if args.ledger:
        raw = json.loads(Path(args.ledger).read_text(encoding="utf-8"))
        ledger = NumberLedger(values=raw.get("values", {}), metadata=raw.get("metadata", {}))
    res = audit_tex(args.tex, ledger=ledger, bib_path=args.bib)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if args.out:
        Path(args.out).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if res["status"] != "FAIL" else 1


def _cmd_gallery(args: argparse.Namespace) -> int:
    from . import plotting
    plotting.set_style()
    import numpy as np
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(0)
    x = np.linspace(0, 6, 100)
    y = np.sin(x) + rng.normal(0, 0.1, x.size)
    figs = {}
    figs["distribution"] = plotting.plot_distribution(rng.normal(size=1000), xlabel="value")
    corr = np.corrcoef(rng.normal(size=(4, 500)))
    figs["correlation_heatmap"] = plotting.plot_correlation_heatmap(corr, ["T", "q", "RH", "w"])
    figs["regression_fit"] = plotting.plot_regression_fit(y + 0.2, y)
    figs["residuals"] = plotting.plot_residuals(y, y - 0.2)
    figs["timeseries"] = plotting.plot_timeseries(None, {"obs": y, "fit": y - 0.2})
    lower, upper = y - 0.3, y + 0.3
    figs["uncertainty"] = plotting.plot_uncertainty(x, y, lower, upper)
    figs["model_comparison"] = plotting.plot_model_comparison(["Mean", "Ridge", "LGBM", "MLP"], [0.9, 0.7, 0.5, 0.55], errors=[0.05, 0.04, 0.03, 0.04])
    figs["sensitivity"] = plotting.plot_sensitivity(np.linspace(0.6, 1.4, 9), np.linspace(0.5, 0.8, 9) ** 2)
    figs["ablation"] = plotting.plot_ablation(["T", "q", "RH", "w"], [0.02, 0.01, -0.03, 0.04])
    lon = np.arange(87.5, 95, 2.5); lat = np.arange(27.5, 35, 2.5)
    field = rng.normal(size=(len(lat), len(lon)))
    figs["spatial_grid"] = plotting.plot_spatial_grid(lon, lat, field, label="kg m$^{-2}$")
    X, Y = np.meshgrid(np.linspace(-2, 2, 50), np.linspace(-2, 2, 50))
    Z = np.exp(-(X**2 + Y**2))
    figs["contour"] = plotting.plot_contour(X[0], Y[:, 0], Z)
    figs["surface3d"] = plotting.plot_surface3d(X[0], Y[:, 0], Z)
    figs["framework"] = plotting.plot_framework(["Problem", "Models", "Validation", "Paper"])
    figs["pipeline"] = plotting.plot_pipeline(["Audit", "Fit", "Validate", "Report"])
    figs["flowchart"] = plotting.plot_flowchart(["Start", "Data ok?", "Model", "Validate?", "Paper"])
    figs["model_structure"] = plotting.plot_model_structure(["Inputs", "Encoder", "Latent", "Decoder"], [(0, 1), (1, 2), (2, 3)])
    figs["pareto"] = plotting.plot_pareto(np.linspace(0, 1, 10), (1 - np.linspace(0, 1, 10)) ** 2 + 0.05)
    figs["calibration"] = plotting.plot_calibration(y, y)
    written = []
    for name, (fig, _) in figs.items():
        written += plotting.save_figure(fig, out / name)
    print(json.dumps({"out_dir": str(out), "figures": [str(p) for p in written], "count": len(figs)}, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="mcm2", description="MCM 2.0 research infrastructure CLI")
    p.add_argument("--version", action="version", version=f"mcm2 {__version__}")
    sub = p.add_subparsers(dest="command")

    sp = sub.add_parser("version", help="print version")
    sp.set_defaults(func=_cmd_version)

    sp = sub.add_parser("audit-csv", help="audit a CSV file")
    sp.add_argument("path")
    sp.add_argument("--out")
    sp.set_defaults(func=_cmd_audit)

    sp = sub.add_parser("workflow", help="print the multi-agent workflow DAG")
    sp.add_argument("--out")
    sp.set_defaults(func=_cmd_workflow)

    sp = sub.add_parser("paper-audit", help="static audit of a LaTeX paper")
    sp.add_argument("tex")
    sp.add_argument("--ledger")
    sp.add_argument("--bib")
    sp.add_argument("--out")
    sp.set_defaults(func=_cmd_paper_audit)

    sp = sub.add_parser("plot-gallery", help="render the full figure-template gallery")
    sp.add_argument("--out", default="templates/figures/gallery")
    sp.set_defaults(func=_cmd_gallery)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return 0
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
