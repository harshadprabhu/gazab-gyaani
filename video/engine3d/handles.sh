#!/usr/bin/env bash
# The last step for every 3D video. One finished video becomes three copies, each only with the name, logo and button of its own platform
# (owner, 1 January 2027: Instagram and Facebook show a video to fewer people when it carries the logo of another app):
#   VIDEO.mp4 = YouTube, and beside it instagram.mp4 and facebook.mp4.
# The name (video/engine/handles-PLATFORM.png) stays all the way through; behind the story one of our characters asks to follow and subscribe
# (video/outro/PLATFORM/0.mp4 to 3.mp4, a different one for each video, or the one OUTRO names; the same one in all three copies).
# usage: handles.sh VIDEO.mp4   (stops with an error, VIDEO.mp4 untouched, when one of the three can't be made)
set -euo pipefail
E="$(cd "$(dirname "$0")/../engine" && pwd)"; O="$(cd "$(dirname "$0")/../outro" && pwd)"; D="$(cd "$(dirname "$1")" && pwd)"
N=${OUTRO:-$(( $(cksum < "$1" | cut -d' ' -f1) % 4 ))}; A="aformat=sample_rates=48000:channel_layouts=stereo"; V="fps=30,scale=1080:1920,setsar=1,format=yuv420p"; PIDS=()
for P in youtube instagram facebook; do
  ffmpeg -nostdin -y -loglevel error -i "$1" -i "$E/handles-$P.png" -i "$O/$P/$N.mp4" -filter_complex "[0:v]$V[a];[2:v]$V[b];[0:a]$A[c];[2:a]$A[d];[a][c][b][d]concat=n=2:v=1:a=1[v][s];[v][1:v]overlay=(W-w)/2:134-h/2:format=auto,format=yuv420p[o]" -map "[o]" -map "[s]" -c:v libx264 -preset "${PRESET:-medium}" -b:v 6500k -maxrate 9000k -bufsize 13000k -c:a aac -b:a 192k -movflags +faststart "$D/names-$P.mp4" & PIDS+=($!)
done
for p in "${PIDS[@]}"; do wait "$p"; done
mv "$D/names-instagram.mp4" "$D/instagram.mp4"; mv "$D/names-facebook.mp4" "$D/facebook.mp4"; mv "$D/names-youtube.mp4" "$1"
