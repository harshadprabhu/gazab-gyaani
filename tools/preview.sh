#!/usr/bin/env bash
# A finished video from stock, ready for the owner's eyes: fetched, measured, with our name and the ending, and a sheet of pictures.
# usage: tools/preview.sh FOLDER_NAME OUT_DIR    makes OUT_DIR/stock.mp4 (as in stock, for tools/check_video.py), final.mp4 (YouTube, send this one), instagram.mp4 and facebook.mp4 (the same video with their own name and button), sheet.jpg
set -euo pipefail
R=harshadprabhu/gazab-gyaani; O="$(mkdir -p "$2" && cd "$2" && pwd)"; H="$(cd "$(dirname "$0")/.." && pwd)"
ID=$(gh api "repos/$R/releases" -q ".[]|select(.tag_name==\"video-stock\")|.assets|sort_by(.created_at)|reverse|.[]|select(.name|startswith(\"$1.\"))|select(.name|endswith(\".mp4\"))|.id" | head -n1)
[ -n "$ID" ] || { echo "NOT READY: $1 is not in stock yet"; exit 3; }
curl -sfL -H "Authorization: Bearer $(gh auth token)" -H "Accept: application/octet-stream" "https://api.github.com/repos/$R/releases/assets/$ID" -o "$O/stock.mp4"
cp "$O/stock.mp4" "$O/final.mp4"; PRESET="${PRESET:-veryfast}" bash "$H/video/engine3d/handles.sh" "$O/final.mp4"
ffmpeg -nostdin -y -loglevel error -i "$O/final.mp4" -vf "fps=1/2.4,scale=250:-1,tile=8x4" -frames:v 1 "$O/sheet.jpg" & ffmpeg -nostdin -hide_banner -i "$O/final.mp4" -af "ebur128=peak=true,silencedetect=n=-40dB:d=0.35" -vf "blackdetect=d=0.2,freezedetect=n=-60dB:d=1" -f null - 2> "$O/log" & wait
echo "without ending: $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$O/stock.mp4") s (45 to 65)"; ffprobe -v error -select_streams v -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of default=nw=1 "$O/final.mp4"
grep -E "^ +(I|Peak):" "$O/log" | tail -n2; grep -oE "silence_(start|duration): [0-9.]+|black_start:[0-9.]+|freeze_start: [0-9.]+" "$O/log" || echo "no long pause, black or frozen part"
echo "Look at $O/sheet.jpg, then send $O/final.mp4"
