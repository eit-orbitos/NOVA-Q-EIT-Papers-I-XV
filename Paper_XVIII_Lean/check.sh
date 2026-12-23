#!/usr/bin/env bash
# Use only the public Paper XVIII R03 material beside this directory.
set -euo pipefail
cd "$(dirname "$0")"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
python3 -I -B check_tables.py --export "$work/rows.txt"
python3 -I -B generate.py "$work/rows.txt" "$work/Replay.lean"
sha256sum "$work/Replay.lean" | cut -d' ' -f1 | sed 's/^/Lean input SHA256 /'
if [[ "${1:-}" == "--prepare" ]]; then
    echo 'Prepared input only. No Lean run requested.'
    exit 0
fi
if ! command -v lean >/dev/null && [[ -x "$HOME/.elan/bin/lean" ]]; then
    export PATH="$HOME/.elan/bin:$PATH"
fi
version="$(lean --version)"
echo "$version"
case "$version" in *"version 4.20.0,"*|*"version 4.20.0 "*) ;; *) echo "Need Lean 4.20.0" >&2; exit 1;; esac
if grep -nE '(^|[^A-Za-z0-9_])(sorry|admit|axiom|native_decide|unsafe)([^A-Za-z0-9_]|$)' "$work/Replay.lean"; then
    echo 'Unexpected declaration or tactic' >&2; exit 1
fi
lean -j2 -s65536 "$work/Replay.lean" 2>&1 | tee "$work/lean.log"
if grep -qE 'sorryAx|ofReduceBool|ofReduceNat|declaration uses .sorry.|error:' "$work/lean.log"; then
    echo 'Unexpected axiom or error' >&2; exit 1
fi
grep -q 'chunk199' "$work/lean.log"
grep -q 'countCheck' "$work/lean.log"
echo 'PASS LEAN R03 | 8 conditional results | 6 rejection examples | 199 batches | 12676 recorded rows'
echo 'Layer 1: 12195, layer 2: 433, obstructed: 48. No modular symbols recomputed.'
