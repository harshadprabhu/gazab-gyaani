#!/usr/bin/env bash
# Draws one machine's share of a video. The video is cut into 72 short parts; machine M (0 to 17) draws parts M, M+18, M+36 and M+54, one on each
# of its 4 processors: every machine gets something of every place, so none waits for a slow scene. A part that fails does not spoil the others.
# usage: tools/piece.sh FOLDER_NAME SOUND_DIR MACHINE|missing OUT_DIR [FRAMES, e.g. 142:283,1264:1418]
#        SOUND_DIR from tools/sound.sh; "missing" draws every part that OUT_DIR does not hold yet; FRAMES: only these, for a mistake in one place
set -euo pipefail
H="$(cd "$(dirname "$0")/.." && pwd)"; D="$(cd "$2" && pwd)"; mkdir -p "$4"; export H D NAME="$1" O="$(cd "$4" && pwd)" T="$(cat "$2/seconds")" SUB=2 W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
cp "$D/bounds.json" "$W/v.bounds.json"; cp "$D/said.json" "$W/v.said.json"
one() { # part, first frame, last + 1
  local f="x-$(printf %02d "$1")of72.mp4" g; [ "$2" -lt "$3" ] || return 0
  node "$H/video/engine3d/render.cjs" "$H/video/whatif/$NAME" "$W/v.bounds.json" "$T" "${NODE_MODULES:-$HOME/node3d/node_modules}" "$H/video/fonts" "$W/$f" "$2" "$3" || { echo "part $1 failed"; return 1; }
  g=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$W/$f" | tr -cd 0-9); [ "$g" = "$(($3 - $2))" ] || { echo "part $1: drew $g of $(($3 - $2)) frames"; return 1; }
  mv "$W/$f" "$O/$f"; echo "part $1 done: frames $2 to $3"
}
export -f one
go() { python3 -I "$H/tools/join.py" parts "$T" "$1" "$O" "$2" | xargs -r -P "$3" -L1 bash -c 'one "$@"' _; }
go "$3" "${5:-}" "${JOBS:-4}" || { echo "Once more, two at a time (big scenes need much memory)"; go "$3" "${5:-}" 2; }
