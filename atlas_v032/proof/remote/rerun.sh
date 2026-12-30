#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c remote.sha256
out=$(mktemp -d ../fresh_native.XXXXXXXX)
printf 'Fresh native files in %s\n' "$out"
cp cases.json audit.py check_basis.py "$out/"
(
  cd "$out"
  run_job() {
    local name=$1
    shift
    local rc=0
    timeout 600 python -u "$@" >"$name.txt" 2>"$name.err" || rc=$?
    printf '%s\n' "$rc" >"$name.status"
    if (( rc != 0 )); then cat "$name.err" >&2; return "$rc"; fi
  }
  run_job gp audit.py gp
  run_job descent audit.py descent
  run_job 251 audit.py 251
  run_job full audit.py -1
  run_job basis check_basis.py
  sha256sum -c ../remote/remote.sha256
)
