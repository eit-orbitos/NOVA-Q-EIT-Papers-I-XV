#!/usr/bin/env bash
# Run in a fresh staging directory with the current release binaries already on PATH.
set -euo pipefail
cd "$(dirname "$0")"
if [[ ${CODESPACES:-} != true ]]; then echo "A GitHub Codespace is required for the remote receipt."; exit 2; fi
mkdir remote
finish() {
 rc=$?
 set +e
 printf 'status=%s\nfinished=%s\n' "$rc" "$(date -u +%FT%TZ)" > remote/exit.txt
 (
 cd remote
 find . -type f ! -name SHA256SUMS -printf '%P\n' | LC_ALL=C sort | xargs -d '\n' sha256sum > SHA256SUMS
 zip -qr ../R05_Lean_Remote_Receipt.zip .
 )
 sha256sum R05_Lean_Remote_Receipt.zip
 echo "EXIT $rc"
}
trap finish EXIT
unset PYTHONOPTIMIZE PYTHONPATH LEAN_PATH
export PYTHONDONTWRITEBYTECODE=1
{
 date -u +%FT%TZ
 uname -srm
 head -1 /etc/os-release
 nproc
 python3 --version
 lean --version
 sha256sum "$(command -v lean)" |cut -c1-64
} |tee remote/system.txt
sha256sum -c INPUTS.sha256 >remote/inputs_before.txt
cp INPUTS.sha256 remote/
if [[ -n $(find . -name '*.olean' -print -quit) ]]; then echo "unexpected compiled file"; exit 1; fi
echo 'Starting unchanged original verification'
date -u +%FT%TZ > remote/start.txt
set +e
python3 -B extra/verify.py > remote/official.log 2>&1
rc=$?
set -e
echo "$rc" > remote/official.exit
tail -6 remote/official.log
[[ $rc == 0 ]]
date -u +%FT%TZ > remote/end.txt
echo 'Starting separate clean compilation and decoder controls'
python3 -B crosscheck.py remote/direct > remote/direct.log 2>&1 || { tail -10 remote/direct.log; exit 3; }
tail -7 remote/direct.log
sha256sum -c INPUTS.sha256 >remote/inputs_after.txt
cmp remote/inputs_before.txt remote/inputs_after.txt
sha256sum remote/{official.log,direct/Witness.log,direct/Threshold.log,direct/summary.json} |tee remote/hashes.txt
