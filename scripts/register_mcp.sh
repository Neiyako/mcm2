#!/usr/bin/env bash
# Register the MCM 2.0 MCP server in OpenClaw (idempotent).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY="$ROOT/.venv/bin/python"
if [ ! -x "$PY" ]; then
  echo "missing $PY; run scripts/deploy_local.sh first" >&2
  exit 1
fi
if ! command -v openclaw >/dev/null 2>&1; then
  echo "openclaw CLI not found; add this to your MCP client config instead:"
  cat "$ROOT/deploy/openclaw-mcp.json"
  exit 0
fi
JSON=$("$PY" - "$ROOT" <<'PY'
import json, os, sys
root = sys.argv[1]
print(json.dumps({
  "command": os.path.join(root, ".venv/bin/python"),
  "args": ["-m", "mcm2.mcp_server"],
  "cwd": root,
  "env": {"MCM2_ALLOWED_ROOTS": root + ":" + os.path.expanduser("~/.openclaw/workspace")},
  "requestTimeoutMs": 30000,
  "connectionTimeoutMs": 10000,
}, ensure_ascii=False))
PY
)
openclaw mcp set mcm2 "$JSON"
openclaw mcp list 2>&1 | grep -E 'mcm2|MCP' || true
