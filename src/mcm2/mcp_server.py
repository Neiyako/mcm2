"""MCM 2.0 MCP server (stdio).

Exposes a small, auditable set of research tools to MCP clients. File access
is restricted to configured roots; the server never writes outside them.
Run with:  python -m mcm2.mcp_server   or   mcm2-mcp
"""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from . import __version__
from .core import environment_snapshot
from .data import audit_dataframe
from .models import fit_model, regression_metrics
from .report import NumberLedger, audit_tex
from .validation import (conformal_report, group_conformal_quantiles, interval_bounds_by_group,
                         split_conformal_intervals)
from .workflow import to_json as workflow_json

try:  # mcp >= 2
    from mcp.server.mcpserver import MCPServer
except Exception:  # pragma: no cover - fallback for mcp < 2
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore

PROJECT_ROOT = Path(__file__).resolve().parents[2]
KB_PATH = PROJECT_ROOT / "knowledge" / "mcm_knowledge.db"
SKILLS_DIR = PROJECT_ROOT / "skills"
CATALOG_DIR = PROJECT_ROOT / "catalog"


def _allowed_roots() -> list[Path]:
    raw = os.environ.get("MCM2_ALLOWED_ROOTS", "")
    roots = [Path(p).expanduser().resolve() for p in raw.split(":") if p.strip()]
    defaults = [Path.cwd().resolve(), PROJECT_ROOT, Path.home().resolve() / ".openclaw" / "workspace"]
    seen: list[Path] = []
    for r in roots + defaults:
        if r.exists() and r not in seen:
            seen.append(r)
    return seen


def _safe_path(path: str, *, must_exist: bool = True) -> Path:
    p = Path(path).expanduser().resolve()
    roots = _allowed_roots()
    if not any(p == r or r in p.parents for r in roots):
        raise ValueError(f"path outside allowed roots: {p}")
    if must_exist and not p.exists():
        raise FileNotFoundError(str(p))
    return p


def _kb_search(query: str, limit: int = 5) -> list[dict[str, Any]]:
    if not KB_PATH.exists():
        return []
    conn = sqlite3.connect(KB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT id,kind,name,summary FROM entries WHERE id IN "
        "(SELECT id FROM entries_fts WHERE entries_fts MATCH ? LIMIT ?)", (query, limit)
    ).fetchall()
    like = f"%{query}%"
    extra = conn.execute(
        "SELECT id,kind,name,summary FROM entries WHERE id LIKE ? OR name LIKE ? OR summary LIKE ? OR body_md LIKE ? LIMIT ?",
        (like, like, like, like, limit)).fetchall()
    conn.close()
    seen = {r["id"] for r in rows}
    out = list(rows) + [r for r in extra if r["id"] not in seen]
    return [dict(r) for r in out[:limit]]


def _parse_frontmatter(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        block = text[3:end] if end != -1 else ""
        for line in block.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def _skills_catalog() -> list[dict[str, Any]]:
    items = []
    for d in sorted(SKILLS_DIR.glob("MCM-*")):
        f = d / "SKILL.md"
        if not f.exists():
            continue
        meta = _parse_frontmatter(f.read_text(encoding="utf-8"))
        items.append({"name": meta.get("name", d.name.lower()), "description": meta.get("description", ""),
                      "path": str(f), "source": str(d)})
    return items


def _model_fit(csv_path: str, target: str, features: list[str], model: str = "ridge",
               test_fraction: float = 0.2, max_rows: int = 200000, seed: int = 42) -> dict[str, Any]:
    p = _safe_path(csv_path)
    df = pd.read_csv(p)
    if len(df) > max_rows:
        df = df.iloc[:max_rows].copy()
    missing = [c for c in [target] + features if c not in df.columns]
    if missing:
        raise ValueError(f"missing columns: {missing}")
    if not 0.05 <= test_fraction <= 0.5:
        raise ValueError("test_fraction must be in [0.05, 0.5]")
    df = df[[target] + features].dropna()
    cut = int(len(df) * (1 - test_fraction))
    if cut < 20:
        raise ValueError("not enough rows after dropna")
    Xtr = df[features].iloc[:cut].to_numpy(float); ytr = df[target].iloc[:cut].to_numpy(float)
    Xte = df[features].iloc[cut:].to_numpy(float); yte = df[target].iloc[cut:].to_numpy(float)
    kwargs: dict[str, Any] = {}
    if model == "ridge":
        kwargs = {"alpha": 1.0}
    elif model == "lasso":
        kwargs = {"alpha": 1e-6}
    res = fit_model(model, Xtr, ytr, Xte, yte, **kwargs)
    return {"model": model, "target": target, "features": features, "n_train": int(cut),
            "n_test": int(len(df) - cut), "train": res.train_metrics, "test": res.test_metrics,
            "fit_seconds": res.fit_seconds, "note": "chronological split by row order"}


def _conformal_tool(y_cal: list[float], pred_cal: list[float], pred_test: list[float],
                    y_test: list[float], alpha: float = 0.1) -> dict[str, Any]:
    yc = np.asarray(y_cal, float); pc = np.asarray(pred_cal, float)
    pt = np.asarray(pred_test, float); yt = np.asarray(y_test, float)
    if not (len(yc) == len(pc) and len(pt) == len(yt) and len(yc) > 10 and len(pt) > 0):
        raise ValueError("arrays must be non-empty and calibration lengths must match")
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0,1)")
    iv = split_conformal_intervals(yc, pc, pt, alpha)
    return {"global": conformal_report(yt, iv["lower"], iv["upper"], alpha=alpha), "q": iv["q"]}


# ---------------- MCP tools ----------------

server = MCPServer(
    name="mcm2",
    version=__version__,
    instructions=(
        "MCM 2.0 research infrastructure tools: audit tabular data, search the mathematical-modeling "
        "knowledge base, inspect the skill catalog and workflow DAG, evaluate conformal intervals, "
        "fit a baseline regression model on a CSV, and audit a LaTeX paper. Paths are restricted to "
        "configured allowed roots (default: cwd, project root, ~/.openclaw/workspace)."
    ),
)


@server.tool(description="Show MCM 2.0 version, knowledge-base counts, skills and MCP tool list.")
def mcm2_info() -> str:
    counts = {}
    if KB_PATH.exists():
        conn = sqlite3.connect(KB_PATH)
        counts = dict(conn.execute("SELECT kind, COUNT(*) FROM entries GROUP BY kind").fetchall())
        conn.close()
    return json.dumps({"version": __version__, "kb_path": str(KB_PATH), "kb_counts": counts,
                       "skills": len(_skills_catalog()), "allowed_roots": [str(p) for p in _allowed_roots()]},
                      ensure_ascii=False, indent=2)


@server.tool(description="Search the MCM 2.0 knowledge base (models, algorithms, papers, failures, datasets).")
def mcm2_kb_search(query: str, limit: int = 5) -> str:
    limit = max(1, min(int(limit), 20))
    return json.dumps(_kb_search(query, limit), ensure_ascii=False, indent=2)


@server.tool(description="List the 12 MCM 2.0 skills with descriptions and paths.")
def mcm2_skills_catalog() -> str:
    return json.dumps(_skills_catalog(), ensure_ascii=False, indent=2)


@server.tool(description="Audit a CSV/TSV/Parquet file: shape, missingness, duplicates, ranges and constant columns.")
def mcm2_audit_csv(path: str, max_rows: int = 200000) -> str:
    p = _safe_path(path)
    if p.suffix.lower() == ".parquet":
        df = pd.read_parquet(p)
    elif p.suffix.lower() in {".tsv", ".txt"}:
        df = pd.read_csv(p, sep="\t")
    else:
        df = pd.read_csv(p)
    if len(df) > max_rows:
        df = df.iloc[:int(max_rows)].copy()
    rep = audit_dataframe(df)
    return json.dumps({"path": str(p), "audited_rows": int(len(df)), **rep.to_dict()}, ensure_ascii=False, indent=2)


@server.tool(description="Return the multi-agent workflow DAG (roles, tasks, topological order, parallel layers).")
def mcm2_workflow_plan() -> str:
    return json.dumps(workflow_json(), ensure_ascii=False, indent=2)


@server.tool(description="Fit a regression model (mean/ols/ridge/lasso/lightgbm/random_forest) on a CSV with a chronological split.")
def mcm2_fit_regression(csv_path: str, target: str, features: list[str], model: str = "ridge",
                        test_fraction: float = 0.2, max_rows: int = 200000) -> str:
    return json.dumps(_model_fit(csv_path, target, features, model, test_fraction, max_rows),
                      ensure_ascii=False, indent=2)


@server.tool(description="Compute split conformal intervals from calibration/test arrays and report coverage/width.")
def mcm2_conformal(y_cal: list[float], pred_cal: list[float], pred_test: list[float],
                   y_test: list[float], alpha: float = 0.1) -> str:
    return json.dumps(_conformal_tool(y_cal, pred_cal, pred_test, y_test, alpha), ensure_ascii=False, indent=2)


@server.tool(description="Static audit of a LaTeX paper: placeholders, figure paths, citations, number macros.")
def mcm2_paper_audit(tex_path: str, ledger_path: str | None = None, bib_path: str | None = None) -> str:
    tex = _safe_path(tex_path)
    ledger = None
    if ledger_path:
        raw = json.loads(_safe_path(ledger_path).read_text(encoding="utf-8"))
        ledger = NumberLedger(values=raw.get("values", {}), metadata=raw.get("metadata", {}))
    bib = str(_safe_path(bib_path)) if bib_path else None
    return json.dumps(audit_tex(tex, ledger=ledger, bib_path=bib), ensure_ascii=False, indent=2)


@server.tool(description="List available MCM 2.0 plotting template functions.")
def mcm2_plot_templates() -> str:
    from . import plotting
    names = sorted(n for n in dir(plotting) if n.startswith("plot_"))
    return json.dumps({"templates": names, "count": len(names)}, ensure_ascii=False, indent=2)


@server.tool(description="Show runtime environment snapshot (Python, packages, git commit).")
def mcm2_environment() -> str:
    return json.dumps(environment_snapshot(), ensure_ascii=False, indent=2)


def main() -> int:
    server.run(transport="stdio")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
