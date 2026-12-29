#!/usr/bin/env bash
# For the workflows: put an official Blood release for Linux on PATH after checking its SHA-256.
# Usage: scripts/install_blood.sh VERSION   (such as 0.0.26)
set -euo pipefail
[[ $1 =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
file=blood-$1-linux-x86_64.tar.gz
cd "$RUNNER_TEMP"
for name in "$file" SHA256SUMS.txt; do
    curl -fsSL --retry 3 -O "https://github.com/anomalyco/blood/releases/download/v$1/$name"
done
grep -E "^[0-9a-f]{64} [ *]$file\$" SHA256SUMS.txt | sha256sum --check --strict -
mkdir blood-bin
tar -xzf "$file" -C blood-bin
echo "$RUNNER_TEMP/blood-bin" >> "$GITHUB_PATH"
echo /usr/lib/llvm-18/bin >> "$GITHUB_PATH"
