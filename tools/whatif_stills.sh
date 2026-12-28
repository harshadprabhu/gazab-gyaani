#!/usr/bin/env bash
# One picture per line of a script, in one sheet, to check the scenes before making the video (about 10 seconds).
# usage: tools/whatif_stills.sh FOLDER_NAME OUT.jpg     needs ffmpeg and three.js + world-atlas (NODE_MODULES)
set -euo pipefail
G="$(cd "$(dirname "$0")/../video" && pwd)"; V="$G/whatif/$1"; [ -d "$V" ] || V="$G/done/$1"; W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT; NM="${NODE_MODULES:-$HOME/.cache/gg/node3d/node_modules}"
[ -d "$NM/three" ] || (mkdir -p "$(dirname "$NM")" && cd "$(dirname "$NM")" && npm init -y >/dev/null && npm i --silent three@0.188.0 world-atlas@2)
read -r T A < <(python3 - "$V/script.json" "$W/b.bounds.json" <<'P'
import json, sys
t = 0; b = []; said = []
for i, l in enumerate(json.load(open(sys.argv[1]))["lines"]):
    P = l.get("say") or [["narrator", l["hi"]]]; n = sum(len(p[1]) for p in P); u = t; D = max(1.6, len(l["hi"]) * .062)
    for p in P: e = u + D * len(p[1]) / n; said.append({"line": i, "who": p[0], "text": p[1], "a": u, "b": e, "open": [round(abs(((k * 7) % 11) / 11 - .3), 2) for k in range(int((e - u) * 30) + 1)]}); u = e
    d = max(1.6, len(l["hi"]) * .062); b.append([t, t + d]); t += d + .24 + l.get("after", 0)
json.dump(b, open(sys.argv[2], "w")); json.dump(said, open(sys.argv[2].replace(".bounds.", ".said."), "w")); print(round(t + 1, 2), ",".join(str(round(x[0] + .3 + (x[1] - x[0]) * .78, 2)) for x in b))
P
)
mkdir "$W/s"; SUB=1 node "$G/engine3d/render.cjs" "$V" "$W/b.bounds.json" "$T" "$NM" "$G/fonts" "$W/s" at "$A"
ffmpeg -y -loglevel error -pattern_type glob -i "$W/s/*.jpg" -vf "scale=300:-1,tile=6x3" -frames:v 1 "$2"
