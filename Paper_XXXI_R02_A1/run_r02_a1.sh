#!/usr/bin/env bash
# Paper XXXI R02-A1. Supply LEAN as an absolute executable path if necessary.
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
exec python code/check_lean_a1.py
