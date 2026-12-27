#!/usr/bin/env bash
# Reproduce the E-2026-CWS stress test from delivered CSVs.
set -euo pipefail
cd "$(dirname "$0")"
PY="$(cd ../.. && pwd)/.venv/bin/python"
if [ ! -x "$PY" ]; then
  echo "missing venv python: $PY (create with: python3 -m venv --system-site-packages .venv && .venv/bin/pip install -e . --no-deps)" >&2
  exit 1
fi
mkdir -p outputs figures validation qa paper
for s in 01_data_audit 02_simulator_audit 03_model_competition 04_validation \
         05_region_totals 06_budget 07_figures 08_nonnegative_constraint 09_make_numbers; do
  echo "== $s =="
  "$PY" "scripts/${s}.py" > "outputs/${s}.run.log" 2>&1 || { echo "FAILED: $s"; tail -40 "outputs/${s}.run.log"; exit 1; }
done
# Paper build (three passes + bibtex)
(
  cd paper
  xelatex -interaction=nonstopmode -halt-on-error main.tex > build1.log 2>&1
  bibtex main > bibtex.log 2>&1
  xelatex -interaction=nonstopmode -halt-on-error main.tex > build2.log 2>&1
  xelatex -interaction=nonstopmode -halt-on-error main.tex > build3.log 2>&1
)
echo "== 10_qa =="
"$PY" scripts/10_qa.py
echo "done. Paper: paper/main.pdf"
