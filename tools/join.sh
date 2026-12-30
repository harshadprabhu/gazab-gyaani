#!/usr/bin/env bash
# The drawn pieces (in the order of their names) and the finished sound become one video.
# usage: join.sh PIECES_DIR SOUND.m4a OUT.mp4 [NEW_PIECES_DIR "142:283 1264:1418"]   (the last two: frames that were drawn again, 18 pieces shared equally among the ranges)
set -euo pipefail
W="$(mktemp -d)"
list() { D="$(readlink -f "$1")"; ls "$D"/*.mp4 | sort > "$W/n"; [ "$(wc -l < "$W/n")" = 18 ] || { echo "STOP: $(wc -l < "$W/n") of 18 pieces in $1"; exit 4; }; }
list "$1"; sed "s/.*/file '&'/" "$W/n" > "$W/all"; IN=(-f concat -safe 0 -i "$W/all"); F=""; J=""; N=0; P=0
if [ -n "${5:-}" ]; then
  list "$4"; R=($5); K=$((18 / ${#R[@]}))
  for r in "${R[@]}"; do
    A=${r%:*}; Z=${r#*:}; sed -n "$((N * K + 1)),$(((N + 1) * K))p" "$W/n" | sed "s/.*/file '&'/" > "$W/r$N"; IN+=(-f concat -safe 0 -i "$W/r$N"); N=$((N + 1))
    F+="[b$((N - 1))]trim=start_frame=$P:end_frame=$A,setpts=PTS-STARTPTS[x$N];[$N:v]settb=1/30,setpts=N[y$N];"; J+="[x$N][y$N]"; P=$Z
  done
  F="[0:v]settb=1/30,setpts=N,split=$((N + 1))$(for i in $(seq 0 $N); do printf '[b%d]' $i; done);$F[b$N]trim=start_frame=$P,setpts=PTS-STARTPTS[z];$J[z]concat=n=$((2 * N + 1)):v=1,fps=30,format=yuv420p[v]"
else F="[0:v]settb=1/30,setpts=N,fps=30,format=yuv420p[v]"; fi
ffmpeg -nostdin -y -loglevel error "${IN[@]}" -i "$2" -filter_complex "$F" -map "[v]" -map "$((N + 1)):a" -c:v libx264 -preset "${PRESET:-medium}" -b:v 7000k -maxrate 9500k -bufsize 14000k -c:a copy -movflags +faststart "$3"; rm -rf "$W"
