#!/usr/bin/env bash
# Puts our YouTube, Instagram and Facebook names (video/engine/handles.png) on a finished 3D video, all the way through.
# usage: handles.sh VIDEO.mp4   (changes the file; stops with an error, file untouched, when it can't)
set -euo pipefail
E="$(cd "$(dirname "$0")/../engine" && pwd)"; T="${1%.mp4}.names.mp4"
ffmpeg -y -loglevel error -i "$1" -i "$E/handles.png" -filter_complex "[0:v][1:v]overlay=(W-w)/2:134-h/2:format=auto,format=yuv420p[v]" -map "[v]" -map 0:a -c:v libx264 -preset "${PRESET:-medium}" -b:v 6500k -maxrate 9000k -bufsize 13000k -c:a copy -movflags +faststart "$T"
mv "$T" "$1"
