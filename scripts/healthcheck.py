#!/usr/bin/env python3
"""Health check for the MCM 2.0 package, knowledge base, catalog, skills and MCP server."""
from __future__ import annotations

import asyncio
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    checks = []
    def add(name, ok, detail=""):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    import mcm2
    add("import_mcm2", True, mcm2.__version__)

    kb = ROOT / "knowledge" / "mcm_knowledge.db"
    counts = {}
    if kb.exists():
        conn = sqlite3.connect(kb)
        counts = dict(conn.execute("SELECT kind, COUNT(*) FROM entries GROUP BY kind").fetchall())
        conn.close()
    add("knowledge_base", kb.exists() and counts.get("model") == 18 and counts.get("foundation") == 12,
        json.dumps(counts, ensure_ascii=False))

    skills = sorted((ROOT / "skills").glob("MCM-*"))
    add("skills_count", len(skills) == 12, str(len(skills)))
    add("skills_installed", len(list((Path.home() / ".openclaw/workspace/skills/mcm").glob("mcm-*"))) == 12,
        str(Path.home() / ".openclaw/workspace/skills/mcm"))

    cat_skills = ROOT / "catalog" / "skills.json"
    cat_tools = ROOT / "catalog" / "mcp-tools.json"
    add("catalog_skills", cat_skills.exists() and json.loads(cat_skills.read_text(encoding="utf-8")).get("count") == 12,
        str(cat_skills))
    add("catalog_tools", cat_tools.exists() and json.loads(cat_tools.read_text(encoding="utf-8")).get("count") == 10,
        str(cat_tools))

    try:
        from mcm2 import mcp_server
        tools = asyncio.run(mcp_server.server.list_tools())
        add("mcp_tools", len(tools) == 10, ",".join(t.name for t in tools))
    except Exception as exc:
        add("mcp_tools", False, f"{type(exc).__name__}: {exc}")

    add("paper_pdf", (ROOT / "stress/E-2026-CWS/paper/main.pdf").exists(),
        str(ROOT / "stress/E-2026-CWS/paper/main.pdf"))
    add("legacy_backup", (ROOT / "history/legacy-skills-20261227.tar.gz").exists(),
        str(ROOT / "history/legacy-skills-20261227.tar.gz"))

    status = "PASS" if all(c["ok"] for c in checks) else "FAIL"
    print(json.dumps({"status": status, "checks": checks}, ensure_ascii=False, indent=2))
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
