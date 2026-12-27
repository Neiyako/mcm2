#!/usr/bin/env python3
"""Standalone MCP stdio smoke test (no Gateway required)."""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


async def main() -> int:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(command=sys.executable, args=["-m", "mcm2.mcp_server"], cwd=str(ROOT))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            results = []
            for tool in ("mcm2_info", "mcm2_skills_catalog", "mcm2_plot_templates"):
                r = await session.call_tool(tool, {})
                text = "".join(getattr(c, "text", "") for c in r.content)
                results.append({"tool": tool, "ok": bool(text), "bytes": len(text)})
            print(json.dumps({"tools": len(tools.tools), "names": [t.name for t in tools.tools],
                              "calls": results}, ensure_ascii=False, indent=2))
            return 0 if len(tools.tools) == 10 and all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
