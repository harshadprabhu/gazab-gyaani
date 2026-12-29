#!/usr/bin/env bash
# A short moving piece of a script without the real voice, to check the movement before GitHub makes the video.
# usage: tools/clip.sh FOLDER_NAME FROM_SECOND TO_SECOND OUT.mp4   (whole seconds; needs three.js + world-atlas in NODE_MODULES)
set -euo pipefail
G="$(cd "$(dirname "$0")/../video" && pwd)"; V="$G/whatif/$1"; [ -d "$V" ] || V="$G/done/$1"; W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT; NM="${NODE_MODULES:-$HOME/.cache/gg/node3d/node_modules}"
[ -d "$NM/three" ] || (mkdir -p "$(dirname "$NM")" && cd "$(dirname "$NM")" && npm init -y >/dev/null && npm i --silent three@0.188.0 world-atlas@2)
T=$(python3 - "$V/script.json" "$W/b.bounds.json" <<'P'
import json, sys
t = 0; b = []; said = []
for i, l in enumerate(json.load(open(sys.argv[1]))["lines"]):
    P = l.get("say") or [["narrator", l["hi"]]]; n = sum(len(p[1]) for p in P); u = t; D = max(1.6, len(l["hi"]) * .062)
    for p in P: e = u + D * len(p[1]) / n; said.append({"line": i, "who": p[0], "text": p[1], "a": u, "b": e, "open": [round(abs(((k * 7) % 11) / 11 - .3), 2) for k in range(int((e - u) * 30) + 1)]}); u = e
    b.append([t, t + D]); t += D + .24 + l.get("after", 0)
json.dump(b, open(sys.argv[2], "w")); json.dump(said, open(sys.argv[2].replace(".bounds.", ".said."), "w")); print(round(t + 1, 2))
P
)
a=$(($2 * 30)); z=$(($3 * 30)); m=$(((a + z) / 2))
node "$G/engine3d/render.cjs" "$V" "$W/b.bounds.json" "$T" "$NM" "$G/fonts" "$W/0.mp4" $a $m > "$W/0.log" 2>&1 & p=$!
node "$G/engine3d/render.cjs" "$V" "$W/b.bounds.json" "$T" "$NM" "$G/fonts" "$W/1.mp4" $m $z > "$W/1.log" 2>&1 & q=$!
wait $p && wait $q || { tail -n4 "$W"/*.log; exit 4; }
printf "file '%s'\n" "$W/0.mp4" "$W/1.mp4" > "$W/l"; ffmpeg -nostdin -y -loglevel error -f concat -safe 0 -i "$W/l" -c copy "$4"; echo "$4"
