#!/usr/bin/env bash
# Tools for drawing on a GitHub machine. A slow download is stopped and tried again (30 December 2026: one in ten machines hung here).
set -euo pipefail
go() { for k in 1 2 3; do timeout -k 5 "$@" && return 0; echo "slow or failed, once more: $2 $3"; sleep 3; done; return 1; }
bash "$(dirname "$0")/get_ffmpeg.sh"
D="$HOME/node3d"; mkdir -p "$D"; cd "$D"; [ -f package.json ] || npm init -y >/dev/null; go 60 npm i --silent three@0.188.0 world-atlas@2 playwright
go 120 npx playwright install chromium >/dev/null
opens() { timeout -k 5 60 node -e "require('playwright').chromium.launch().then(b => b.close()).catch(e => { console.log(String(e).slice(0, 300)); process.exit(1); })"; }
opens || { echo "The browser needs more parts"; go 150 npx playwright install --with-deps chromium >/dev/null; opens; } # GitHub machines have Chrome, so its parts are there already
