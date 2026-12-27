#!/usr/bin/env bash
# Make one Gazab Gyaani short from a queue folder (script.json + its pictures).
# usage: video/make.sh video/queue/<NNN-slug> OUT_DIR
# Writes OUT_DIR/video.mp4, cover.jpg, post.txt. Free tools only: Supertonic 3 voice (sherpa-onnx),
# original music made in code, ffmpeg. Nothing here uploads or posts anything.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
SRC="$(readlink -f "$1")"; OUT="$(mkdir -p "$2" && readlink -f "$2")"
SCRIPT="$SRC/script.json"; IMGS="$SRC"; FONTS="$D/fonts"
MODEL="${MODEL_DIR:-$HOME/.cache/gg/supertonic3}"
URL="https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2"
if [ ! -f "$MODEL/vocoder.int8.onnx" ]; then
  mkdir -p "$(dirname "$MODEL")/dl"; curl -sfL "$URL" -o "$(dirname "$MODEL")/dl/st3.tar.bz2"
  tar -xjf "$(dirname "$MODEL")/dl/st3.tar.bz2" -C "$(dirname "$MODEL")/dl"
  rm -rf "$MODEL"; mv "$(dirname "$MODEL")/dl/sherpa-onnx-supertonic-3-tts-int8-2026-05-11" "$MODEL"; rm -rf "$(dirname "$MODEL")/dl"
fi
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT
# SRC_SCRIPT: start from another copy of the script (e.g. the Hindi run's resolved one, to reuse its clips).
# VOICE_LANG=en: make the English version (English voice and post), for YouTube.
IN="${SRC_SCRIPT:-$SRC/script.json}"
python3 "$D/engine/punch.py" "$IN" "$WORK/script.punch.json"; IN="$WORK/script.punch.json"
if [ "${VOICE_LANG:-hi}" = "en" ]; then python3 "$D/engine/english.py" "$IN" "$WORK/script.in.json"; IN="$WORK/script.in.json"; fi
python3 "$D/engine/check_script.py" "$IN" "$IMGS"
export CLIPS_DIR="${CLIPS_DIR:-$WORK/clips}"
python3 "$D/engine/fetch_clips.py" "$IN" "$CLIPS_DIR" "$WORK/script.json" "$D/used_clips.txt"
SCRIPT="$WORK/script.json"
python3 "$D/engine/voice.py" "$MODEL" "$SCRIPT" "$WORK/voice.wav"
# time after the last word: 1.4 s for a long video, 0.6 s for a Short so it loops quickly
TAIL=$(python3 -c "import json,sys;print(1.4 if json.load(open(sys.argv[1])).get('format')=='landscape' else 0.6)" "$SCRIPT")
TOTAL=$(python3 -c "import json,sys;b=json.load(open(sys.argv[1]));print(round(b[-1][1]+0.3+float(sys.argv[2]),2))" "$WORK/voice.wav.bounds.json" "$TAIL")
python3 "$D/engine/music.py" "$WORK/music.wav" "$TOTAL"
NF=$(python3 -c "print(int($TOTAL*30))"); P=${PARTS:-4}
for i in $(seq 0 $((P-1))); do
  F0=$((NF*i/P)) F1=$((NF*(i+1)/P)) TOTAL=$TOTAL python3 "$D/engine/render.py" "$SCRIPT" "$IMGS" "$FONTS" "$WORK/voice.wav.bounds.json" "$WORK/part$i.mp4" > "$WORK/log$i.txt" 2>&1 &
done
if python3 -c "import json,sys;sys.exit(0 if json.load(open(sys.argv[1])).get('format')=='landscape' else 1)" "$SCRIPT"; then
  while [ -n "$(jobs -r)" ]; do sleep 120; echo "rendering: $(tail -qn1 "$WORK"/log*.txt 2>/dev/null | tr '\n' ' ')"; done
fi
wait
for i in $(seq 0 $((P-1))); do echo "file '$WORK/part$i.mp4'"; done > "$WORK/list.txt"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$WORK/list.txt" -c copy "$WORK/video.mp4"
GOT=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 "$WORK/video.mp4")
if [ "$GOT" != "$NF" ]; then echo "STOP: rendered $GOT of $NF frames"; tail -5 "$WORK"/log*.txt; exit 4; fi
ffmpeg -y -loglevel error -i "$WORK/voice.wav" -ar 48000 "$WORK/voice48.wav"
python3 "$D/engine/sfx.py" "$SCRIPT" "$WORK/voice.wav.bounds.json" "$TOTAL" "$WORK/sfx.wav"
python3 "$D/engine/mix.py" "$WORK/voice48.wav" "$WORK/music.wav" "$TOTAL" "$WORK/raw.wav" "$WORK/sfx.wav"
ffmpeg -y -loglevel error -i "$WORK/raw.wav" -af "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000" -ac 2 "$WORK/mix.wav"
ffmpeg -y -loglevel error -i "$WORK/video.mp4" -i "$WORK/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 4500k -maxrate 6000k -bufsize 9000k -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT/video.mp4"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT/video.mp4")
python3 -c "import sys; d,t=float(sys.argv[1]),float(sys.argv[2]); sys.exit(0 if abs(d-t)<0.3 else 'STOP: video is %.2fs, expected %.2fs' % (d,t))" "$DUR" "$TOTAL"
TOTAL=$TOTAL python3 "$D/engine/render.py" "$SCRIPT" "$IMGS" "$FONTS" "$WORK/voice.wav.bounds.json" "$WORK/x.mp4" "$OUT/cover.jpg"
python3 "$D/engine/post_text.py" "$SCRIPT" > "$OUT/post.txt"
cp "$SCRIPT" "$OUT/script.resolved.json"
echo "DONE $OUT/video.mp4 ($(du -h "$OUT/video.mp4" | cut -f1), ${TOTAL}s)"
