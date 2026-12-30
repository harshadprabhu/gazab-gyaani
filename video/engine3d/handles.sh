#!/usr/bin/env bash
# The last step for every 3D video: our YouTube, Instagram and Facebook names (video/engine/handles.png) all the way through,
# and a short ending where one of our characters asks to follow and subscribe (video/outro/0.mp4 to 3.mp4, a different one for each video, or the one OUTRO names).
# usage: handles.sh VIDEO.mp4   (changes the file; stops with an error, file untouched, when it can't)
set -euo pipefail
E="$(cd "$(dirname "$0")/../engine" && pwd)"; O="$(cd "$(dirname "$0")/../outro" && pwd)"; T="${1%.mp4}.names.mp4"
N=${OUTRO:-$(( $(cksum < "$1" | cut -d' ' -f1) % 4 ))}; A="aformat=sample_rates=48000:channel_layouts=stereo"; V="fps=30,scale=1080:1920,setsar=1,format=yuv420p"
ffmpeg -nostdin -y -loglevel error -i "$1" -i "$E/handles.png" -i "$O/$N.mp4" -filter_complex "[0:v]$V[a];[2:v]$V[b];[0:a]$A[c];[2:a]$A[d];[a][c][b][d]concat=n=2:v=1:a=1[v][s];[v][1:v]overlay=(W-w)/2:134-h/2:format=auto,format=yuv420p[o]" -map "[o]" -map "[s]" -c:v libx264 -preset "${PRESET:-medium}" -b:v 6500k -maxrate 9000k -bufsize 13000k -c:a aac -b:a 192k -movflags +faststart "$T"
mv "$T" "$1"
