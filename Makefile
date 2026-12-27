SHELL := /bin/bash
PY := .venv/bin/python

.PHONY: install catalog skills mcp health test paper clean

install:
	bash scripts/deploy_local.sh

catalog:
	$(PY) scripts/build_catalog.py

skills:
	$(PY) scripts/install_skills.py

mcp:
	bash scripts/register_mcp.sh

health:
	$(PY) scripts/healthcheck.py

# Tests are run by the human operator, not by the AI assistant.
test:
	$(PY) -m pytest tests/ -q

paper:
	bash stress/E-2026-CWS/run_all.sh

clean:
	find . -name '__pycache__' -type d -prune -exec rm -rf {} +
