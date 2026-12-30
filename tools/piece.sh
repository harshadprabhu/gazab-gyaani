#!/usr/bin/env bash
# Draws one of the 18 pieces of a video. usage: tools/piece.sh FOLDER_NAME SOUND_DIR PART OUT_DIR     (SOUND_DIR from tools/sound.sh)
set -euo pipefail
H="$(cd "$(dirname "$0")/.." && pwd)"; D="$(cd "$2" && pwd)"; mkdir -p "$4"; O="$(cd "$4" && pwd)/x-$(printf %02d "$3").mp4"; T=$(cat "$D/seconds"); W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
F=$(python3 -c "print(int(float('$T') * 30))"); A=$((F * $3 / 18)); Z=$((F * ($3 + 1) / 18)); M=$(((A + Z) / 2)); cp "$D/bounds.json" "$W/v.bounds.json"; cp "$D/said.json" "$W/v.said.json"; export SUB=2
R() { node "$H/video/engine3d/render.cjs" "$H/video/whatif/$1" "$W/v.bounds.json" "$T" "${NODE_MODULES:-$HOME/node3d/node_modules}" "$H/video/fonts" "$2" "$3" "$4"; }
R "$1" "$W/a.mp4" "$A" "$M" & x=$!; R "$1" "$W/b.mp4" "$M" "$Z" & y=$!; wait $x; wait $y
printf "file '%s'\n" "$W/a.mp4" "$W/b.mp4" > "$W/l"; ffmpeg -nostdin -y -loglevel error -f concat -safe 0 -i "$W/l" -c copy "$W/o.mp4"
G=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$W/o.mp4" | tr -cd 0-9); [ "$G" = "$((Z - A))" ] || { echo "STOP: drew $G of $((Z - A)) frames"; exit 4; }
mv "$W/o.mp4" "$O"; echo "piece $3: frames $A to $Z"
