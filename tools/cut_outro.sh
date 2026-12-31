#!/usr/bin/env bash
# Cuts the four short endings out of the video made from video/outro for one platform and keeps them as video/outro/PLATFORM/0.mp4 to 3.mp4.
# usage: tools/cut_outro.sh VIDEO.mp4 BOUNDS.json youtube|instagram|facebook
set -euo pipefail
V="$(readlink -f "$1")"; B="$(readlink -f "$2")"; P="${3:?which platform}"; cd "$(dirname "$0")/.."; mkdir -p "video/outro/$P"
python3 -c "
import json,sys; b=json.load(open(sys.argv[1])); s=[0]+[x[0]+.3-.12 for x in b[1:]]+[b[-1][1]+.9]
for i in range(4): print(i, round(s[i]*30)/30+1/30*(i>0), round(s[i+1]*30)/30)" "$B" | while read -r i a z; do d=$(python3 -c "print(round($z-$a-.034,3))")
  ffmpeg -nostdin -y -loglevel error -ss "$a" -t "$d" -i "$V" -af "afade=t=in:d=0.03,afade=t=out:st=$(python3 -c "print($d-.35)"):d=0.35" -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart "video/outro/$P/$i.mp4"; done
ls -la "video/outro/$P"
