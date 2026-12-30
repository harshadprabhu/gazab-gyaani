#!/usr/bin/env bash
# The drawn pieces (in the order of their names) and the finished sound become one video. usage: join.sh PIECES_DIR SOUND.m4a OUT.mp4
set -euo pipefail
L="$(mktemp)"; D="$(readlink -f "$1")"; N=0; for f in $(ls "$D"/*.mp4 | sort); do echo "file '$f'" >> "$L"; N=$((N + 1)); done
[ "$N" = 18 ] || { echo "STOP: $N of 18 pieces"; exit 4; }
ffmpeg -nostdin -y -loglevel error -f concat -safe 0 -i "$L" -i "$2" -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 7000k -maxrate 9500k -bufsize 14000k -pix_fmt yuv420p -c:a copy -shortest -movflags +faststart "$3"; rm -f "$L"
