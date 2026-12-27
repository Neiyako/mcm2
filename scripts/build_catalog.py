#!/usr/bin/env python3
"""Build the MCM 2.0 catalog: skills.json, mcp-tools.json, CATALOG.md."""
from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
OUT = ROOT / "catalog"


def parse_frontmatter(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        block = text[3:end] if end != -1 else ""
        for line in block.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def build_skills() -> list[dict]:
    items = []
    for d in sorted(SKILLS.glob("MCM-*")):
        f = d / "SKILL.md"
        if not f.exists():
            continue
        meta = parse_frontmatter(f.read_text(encoding="utf-8"))
        body = f.read_text(encoding="utf-8")
        items.append({
            "name": meta.get("name", d.name.lower()),
            "title": d.name,
            "description": meta.get("description", ""),
            "path": str(f.relative_to(ROOT)),
            "files": sum(1 for p in d.rglob("*") if p.is_file()),
            "bytes": sum(p.stat().st_size for p in d.rglob("*") if p.is_file()),
            "outputs": re.findall(r"`([^`]+\.(?:md|json|csv|tex|py))`", body)[:8],
        })
    return items


def build_mcp_tools() -> list[dict]:
    from mcm2 import mcp_server

    async def _list():
        return await mcp_server.server.list_tools()

    tools = asyncio.run(_list())
    out = []
    for t in tools:
        out.append({
            "name": t.name,
            "description": t.description or "",
            "input_schema": getattr(t, "inputSchema", None) or getattr(t, "input_schema", {}),
        })
    return out


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    skills = build_skills()
    tools = build_mcp_tools()
    (OUT / "skills.json").write_text(json.dumps({"count": len(skills), "skills": skills}, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "mcp-tools.json").write_text(json.dumps({"count": len(tools), "server": "mcm2", "tools": tools}, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# MCM 2.0 收录列表（Skills + MCP Tools）", "",
        f"- Skills: **{len(skills)}**", f"- MCP tools: **{len(tools)}**（server `mcm2`，stdio）", "",
        "## Skills", "", "| # | Name | 说明 | 源文件 |", "|---|---|---|---|",
    ]
    for i, s in enumerate(skills, 1):
        lines.append(f"| {i} | `{s['name']}` | {s['description']} | `{s['path']}` |")
    lines += ["", "## MCP Tools", "", "| # | Tool | 说明 |", "|---|---|---|"]
    for i, t in enumerate(tools, 1):
        lines.append(f"| {i} | `{t['name']}` | {t['description']} |")
    lines += ["", "## 部署", "",
              "```bash", "python3 -m venv --system-site-packages .venv", ".venv/bin/pip install -e '.[mcp]'",
              ".venv/bin/python scripts/build_catalog.py", "bash scripts/deploy_local.sh", "```", ""]
    (OUT / "CATALOG.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"skills": len(skills), "mcp_tools": len(tools), "out": str(OUT)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
