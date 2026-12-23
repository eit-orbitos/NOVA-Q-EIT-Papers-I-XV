#!/usr/bin/env bash
# Checks the corrected Proposition 2.5(ii) of Paper XVIII R04 with Lean 4.20.0, without Mathlib.
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v lean >/dev/null && [[ -x "$HOME/.elan/bin/lean" ]]; then
    export PATH="$HOME/.elan/bin:$PATH"
fi
version="$(lean --version)"
echo "$version"
case "$version" in *"version 4.20.0,"*|*"version 4.20.0 "*) ;; *) echo "Need Lean 4.20.0" >&2; exit 1;; esac
if grep -nE '(^|[^A-Za-z0-9_])(sorry|admit|axiom|native_decide|unsafe)([^A-Za-z0-9_]|$)' Correction_2_5.lean; then
    echo 'Unexpected declaration or tactic' >&2; exit 1
fi
log="$(mktemp)"
trap 'rm -f "$log"' EXIT
lean Correction_2_5.lean 2>&1 | tee "$log"
if grep -qE 'sorryAx|ofReduceBool|ofReduceNat|declaration uses .sorry.|error:' "$log"; then
    echo 'Unexpected axiom or error' >&2; exit 1
fi
for name in old_claim_fails never_certifies p_squared_iff case_ii two_not_excluded; do
    grep -q "PaperXVIIIFix.$name' depends on axioms" "$log"
done
echo 'PASS LEAN R04 | Proposition 2.5(ii) | 5 theorems | exponent 2 or 3 gives p^2 | no sorry'
