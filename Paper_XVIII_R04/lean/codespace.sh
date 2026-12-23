#!/usr/bin/env bash
# Temporary, digest-pinned Lean 4.20.0 for x86-64 Linux (GitHub Codespaces). No sudo.
set -euo pipefail
cd "$(dirname "$0")"
[[ "$(uname -sm)" == 'Linux x86_64' ]] || { echo 'Use check.sh with Lean 4.20.0 on your system.'; exit 1; }
tool="$(mktemp -d)"
trap 'rm -rf "$tool"' EXIT
echo "Revision: $(git rev-parse --verify HEAD 2>/dev/null || echo 'local archive')"
if command -v zstd >/dev/null; then
    file=lean-4.20.0-linux.tar.zst
    sha=f3b058430f87dd9569c7ebd269f0af1be7b010b754849b543ee6cf9ccc08d4f0
else
    file=lean-4.20.0-linux.zip
    sha=b2d5f83c81df428a79e1d537258c8e5911195115403e78f8fdb239100a7ec29b
fi
echo "Fetching $file"
curl --proto '=https' --proto-redir '=https' -fsSL --retry 2 --max-time 180 "https://github.com/leanprover/lean4/releases/download/v4.20.0/$file" -o "$tool/$file"
echo "$sha  $tool/$file" | sha256sum -c -
if [[ "$file" == *.zip ]]; then
    unzip -q "$tool/$file" -d "$tool"
else
    tar --zstd -xf "$tool/$file" -C "$tool"
fi
export PATH="$tool/lean-4.20.0-linux/bin:$PATH"
bash check.sh
