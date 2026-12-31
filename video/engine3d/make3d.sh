#!/usr/bin/env bash
# Make one 3D "what if" Short. usage: video/engine3d/make3d.sh video/whatif/<NAME> OUT_DIR
# Free tools only: voice (Supertonic), three.js in headless Chromium for the 3D, music made in code, ffmpeg. Uploads nothing.
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"; G="$(dirname "$E")"; V="$(readlink -f "$1")"; OUT="$(mkdir -p "$2" && readlink -f "$2")"
MODEL="${MODEL_DIR:-$HOME/.cache/gg/supertonic3}"; NM="${NODE_MODULES:-$HOME/.cache/gg/node3d/node_modules}"
N=sherpa-onnx-supertonic-3-tts-int8-2026-05-11
if [ ! -f "$MODEL/vocoder.int8.onnx" ]; then  # same voice model as video/make.sh
  L="$(dirname "$MODEL")/dl"; mkdir -p "$L"; curl -sfL "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/$N.tar.bz2" | tar -xj -C "$L"; rm -rf "$MODEL"; mv "$L/$N" "$MODEL"; rm -rf "$L"
fi
[ -d "$NM/three" ] || (mkdir -p "$(dirname "$NM")" && cd "$(dirname "$NM")" && npm init -y >/dev/null && npm i --silent three@0.188.0 world-atlas@2)
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT; S="$V/script.json"
if python3 -c "import json,sys;sys.exit(json.load(open(sys.argv[1])).get('voice',{}).get('engine')!='fun')" "$S"; then  # expressive voices, one per character
  CB="$HOME/.cache/gg/chatterbox-v3"; WH="$HOME/.cache/gg/whisper-small"; H=https://huggingface.co; mkdir -p "$CB" "$WH"
  get() { [ -s "$2" ] || { curl -sfL --retry 6 --retry-delay 20 --retry-all-errors -o "$2.part" "$H/$1" && mv "$2.part" "$2"; }; }
  for f in ve.pt s3gen.pt grapheme_mtl_merged_expanded_v1.json conds.pt Cangjie5_TC.json; do get "ResembleAI/chatterbox/resolve/main/$f" "$CB/$f"; done
  get ResembleAI/chatterbox/resolve/main/t3_mtl23ls_v3.safetensors "$CB/t3_mtl23ls_v2.safetensors"  # the library looks for the old file name
  for f in config.json model.bin tokenizer.json vocabulary.txt; do get "Systran/faster-whisper-small/resolve/main/$f" "$WH/$f"; done
  VP="${VOICE_PYTHON:-python3}"  # one at a time: the voice model needs about 5 GB of memory
  "$VP" "$G/engine/voice_fun.py" "$MODEL" "$CB" "$WH" "$S" "$W/v.wav" 0 1 > "$W/voice" 2>&1 || { tail -n15 "$W/voice"; exit 4; }; grep "^line" "$W/voice"
  "$VP" "$G/engine/tail.py" "$WH" "$S" "$W/v.wav"  # nothing after the last word of a line
  "$VP" "$G/engine/tight.py" "$W/v.wav"  # no long pauses inside a line, all voices equally loud
  "$VP" "$G/engine/voice_fun.py" "$MODEL" "$CB" "$WH" "$S" "$W/v.wav" -1 0
else python3 "$G/engine/voice.py" "$MODEL" "$S" "$W/v.wav"; fi
T=$(python3 -c "import json,sys;print(round(json.load(open(sys.argv[1]))[-1][1]+.9,2))" "$W/v.wav.bounds.json"); NF=$(python3 -c "print(int($T*30))"); P=${PARTS:-4}
for i in $(seq 0 $((P-1))); do node "$E/render.cjs" "$V" "$W/v.wav.bounds.json" "$T" "$NM" "$G/fonts" "$W/p$i.mp4" $((NF*i/P)) $((NF*(i+1)/P)) > "$W/log$i" 2>&1 & echo "file '$W/p$i.mp4'" >> "$W/list"; done; wait
ffmpeg -y -loglevel error -f concat -safe 0 -i "$W/list" -c copy "$W/video.mp4" || { tail -n4 "$W"/log*; exit 4; }
GOT=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of default=nw=1:nk=1 "$W/video.mp4" | head -n1 | tr -cd 0-9)
[ "$GOT" = "$NF" ] || { echo "STOP: drew $GOT of $NF frames"; tail -n4 "$W"/log*; exit 4; }
ffmpeg -y -loglevel error -i "$W/v.wav" -ar 48000 "$W/v48.wav"
python3 "$E/baraat_music.py" "$S" "$W/v.wav.bounds.json" "$T" "$W/music.wav" "$W/sfx.wav"
python3 "$G/engine/mix.py" "$W/v48.wav" "$W/music.wav" "$T" "$W/raw.wav" "$W/sfx.wav"
ffmpeg -y -loglevel error -i "$W/video.mp4" -i "$W/raw.wav" -map 0:v -map 1:a -af "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000" -c:v libx264 -preset medium -b:v 5500k -maxrate 8000k -bufsize 12000k -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT/video.mp4"
cp "$W/v.wav.bounds.json" "$OUT/bounds.json"; cp "$S" "$OUT/script.resolved.json"; python3 "$G/engine/post_text.py" "$S" > "$OUT/post.txt"
ffmpeg -y -loglevel error -ss 1 -i "$OUT/video.mp4" -frames:v 1 -q:v 2 "$OUT/cover.jpg"
echo "DONE $OUT/video.mp4 ($(du -h "$OUT/video.mp4" | cut -f1), ${T}s)"
