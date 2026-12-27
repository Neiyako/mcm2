import asyncio
from pathlib import Path

import pytest


def test_mcp_server_lists_ten_tools():
    from mcm2 import mcp_server

    tools = asyncio.run(mcp_server.server.list_tools())
    names = {t.name for t in tools}
    assert len(tools) == 10
    assert {"mcm2_info", "mcm2_kb_search", "mcm2_audit_csv", "mcm2_conformal"} <= names


def test_safe_path_blocks_outside_roots(tmp_path, monkeypatch):
    from mcm2 import mcp_server

    monkeypatch.setenv("MCM2_ALLOWED_ROOTS", str(tmp_path))
    ok = tmp_path / "ok.csv"
    ok.write_text("a,b\n1,2\n", encoding="utf-8")
    assert mcp_server._safe_path(str(ok)) == ok.resolve()
    with pytest.raises(ValueError):
        mcp_server._safe_path("/etc/passwd")


def test_catalog_matches_skills():
    root = Path(__file__).resolve().parents[1]
    import json

    data = json.loads((root / "catalog" / "skills.json").read_text(encoding="utf-8"))
    assert data["count"] == 12
    names = {s["name"] for s in data["skills"]}
    assert "mcm-01-problem-analysis" in names
    assert "mcm-12-paper-qa" in names
