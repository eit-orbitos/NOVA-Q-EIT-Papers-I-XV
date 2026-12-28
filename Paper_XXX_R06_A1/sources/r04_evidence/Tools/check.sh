#!/usr/bin/env bash
# Reproduce the public two-worker experiment with dependencies already installed.
set -euo pipefail
cd "$(dirname "$0")/../../code/run"
python -B replay.py --workers 2
python -B ../../r04_evidence/Tools/squeeze.py .
python -B ../../r04_evidence/Tools/audit_tables.py .
