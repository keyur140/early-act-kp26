#!/usr/bin/env bash
# EARLY-ACT KP26 - KEYUR SHAILESHKUMAR PATEL (ORCID 0009-0008-5261-043X)
# Conducted independently; not an official Brunel University London project.
# One command: install, test, validate on fake worlds, download a small real snapshot, run the exploratory stage.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
export PYTHONPATH=src
# one maths thread per process: faster when several runs share a computer, and the same numbers on every rerun
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m pytest -q
python -m earlyact validate
python -m earlyact fetch --region "${REGION:-east_africa}" --last-year 2019
python -m earlyact run --region "${REGION:-east_africa}"
python -m earlyact hash-code
echo "Done. Open the newest folder in runs/: reports/report.pdf and site/index.html"
