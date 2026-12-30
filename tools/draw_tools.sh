#!/usr/bin/env bash
# Tools for drawing on a GitHub machine. A slow download is stopped and tried again (30 December 2026: one in ten machines hung here).
set -euo pipefail
go() { for k in 1 2 3; do timeout -k 5 "$@" && return 0; echo "slow or failed, once more: $2 $3"; sleep 3; done; return 1; }
go 60 sudo apt-get update -qq; go 120 sudo apt-get install -y -qq ffmpeg >/dev/null
D="$HOME/node3d"; mkdir -p "$D"; cd "$D"; [ -f package.json ] || npm init -y >/dev/null; go 60 npm i --silent three@0.188.0 world-atlas@2 playwright
go 120 npx playwright install --with-deps chromium >/dev/null
