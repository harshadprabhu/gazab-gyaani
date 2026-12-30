#!/usr/bin/env bash
# ffmpeg and ffprobe on a GitHub machine: first the usual way; when that server hangs (30 December 2026: two of 18 machines), ready-made ones from npm.
set -uo pipefail
have() { command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null; }
have && exit 0
A="-o Acquire::http::Timeout=15 -o Acquire::Retries=1 -o DPkg::Lock::Timeout=20"
timeout -k 5 45 sudo apt-get $A update -qq; timeout -k 5 75 sudo apt-get $A install -y -qq ffmpeg >/dev/null; have && exit 0
echo "The usual server hangs, taking ffmpeg from npm"; D="$(mktemp -d)"; cd "$D"; npm init -y >/dev/null
for k in 1 2 3; do timeout -k 5 90 npm i --silent @ffmpeg-installer/linux-x64@4 @ffprobe-installer/linux-x64@5 && break; sleep 3; done
for n in ffmpeg ffprobe; do sudo install -m 755 "node_modules/@$n-installer/linux-x64/$n" "/usr/local/bin/$n"; done; have
