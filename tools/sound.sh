#!/usr/bin/env bash
# The finished sound of one video: spoken pieces (made by several machines) + music + effects, and the exact times for the drawing.
# usage: tools/sound.sh FOLDER_NAME DIR     DIR holds v.wav.LINE.PART.npy; adds sound.m4a, bounds.json, said.json, seconds. A missing piece is spoken here.
set -euo pipefail
H="$(cd "$(dirname "$0")/.." && pwd)"; S="$H/video/whatif/$1/script.json"; D="$(cd "$2" && pwd)"; G="${MODELS:-$HOME/.cache/gg}"; P="${VOICE_PYTHON:-python3}"
say() { "$P" "$H/video/engine/voice_fun.py" "$G/supertonic3" "$G/chatterbox-v3" "$G/whisper-small" "$S" "$D/v.wav" "$1" "$2"; }
gone() { "$P" - "$S" "$D" <<'Y'
import json, os, sys
L = json.load(open(sys.argv[1]))["lines"]; print(sum(not os.path.exists(f"{sys.argv[2]}/v.wav.{i}.{j}.npy") for i, l in enumerate(L) for j in range(len(l.get("say") or [0]))))
Y
}
N=$(gone); [ "$N" = 0 ] || { echo "$N pieces are missing, speaking them here"; KEEP=1 say 0 1 2>&1 | grep -a "^line\|Error" || true; }
[ "$(gone)" = 0 ] || { echo "STOP: some lines have no voice"; exit 4; }
"$P" "$H/video/engine/tail.py" "$G/whisper-small" "$S" "$D/v.wav"; "$P" "$H/video/engine/tight.py" "$D/v.wav"; say -1 0
mv "$D/v.wav.bounds.json" "$D/bounds.json"; mv "$D/v.wav.said.json" "$D/said.json"
T=$("$P" -c "import json,sys;print(round(json.load(open(sys.argv[1]))[-1][1]+.9,2))" "$D/bounds.json"); echo "$T" > "$D/seconds"
ffmpeg -nostdin -y -loglevel error -i "$D/v.wav" -ar 48000 "$D/v48.wav"
"$P" "$H/video/engine3d/baraat_music.py" "$S" "$D/bounds.json" "$T" "$D/music.wav" "$D/sfx.wav"
"$P" "$H/video/engine/mix.py" "$D/v48.wav" "$D/music.wav" "$T" "$D/raw0.wav" "$D/sfx.wav"
"$P" "$H/video/engine/effects.py" "$S" "$D/bounds.json" "$D/said.json" "$T" "$D/raw0.wav" "$D/raw.wav"
ffmpeg -nostdin -y -loglevel error -i "$D/raw.wav" -af "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad" -t "$T" -c:a aac -b:a 192k "$D/sound.m4a"
"$P" "$H/tools/check_video.py" sound "$D/sound.m4a" "$D/said.json" "$S" "$D/v.wav"   # the owner's rules: no hiss, no holes
echo "Sound ready: $T s"
