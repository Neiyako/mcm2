#!/usr/bin/env bash
# One-shot local production deployment: venv, package, catalog, skills, MCP registration, healthcheck.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [ ! -x .venv/bin/python ]; then
  python3 -m venv --system-site-packages .venv
fi
.venv/bin/pip install -e '.[mcp]' --quiet
.venv/bin/python scripts/build_catalog.py
.venv/bin/python scripts/install_skills.py
bash scripts/register_mcp.sh
.venv/bin/python scripts/healthcheck.py
