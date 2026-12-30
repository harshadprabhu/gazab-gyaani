#!/usr/bin/env python3
"""Drawn pieces and the finished sound become one video.
usage: join.py SECONDS SOUND.m4a OUT.mp4 DIR[=142:283,1264:1418] [DIR=... ...]
Each DIR holds the pieces of one drawing run (<take>-00.mp4 to -17.mp4), each =part the frames that run drew ("only" in video/fast.json).
A later DIR wins over an earlier one; a frame nobody drew stops the work. Needs ffmpeg."""
import glob, os, re, subprocess, sys
N = 18


def spans(total, only=None):
    """Frames (first, last + 1) of each of the 18 pieces: the same sum as in .github/workflows/fast-video.yml."""
    r = only or [(0, total)]; k = N // len(r)
    return [(s + (e - s) * (p % k) // k, s + (e - s) * (p % k + 1) // k) for p in range(N) for s, e in [r[min(p // k, len(r) - 1)]]]


def plan(total, runs):
    """runs: [(only, {piece number: file})]. Returns [(file, first frame inside it, last + 1)]."""
    own = [None] * total
    for only, files in runs:
        for p, (a, z) in enumerate(spans(total, only)):
            if p in files:
                for f in range(a, z): own[f] = (files[p], f - a)
    gone = [i for i, o in enumerate(own) if o is None]
    if gone: raise SystemExit(f"STOP: {len(gone)} frames were not drawn, the first is {gone[0]}")
    out = []
    for f, i in own:
        if out and out[-1][0] == f and out[-1][2] == i: out[-1][2] += 1
        else: out.append([f, i, i + 1])
    return [tuple(x) for x in out]


def main(sec, sound, out, *dirs):
    total = int(float(sec) * 30); runs = []
    for d in dirs:
        d, _, o = d.partition("="); runs.append(([tuple(map(int, x.split(":"))) for x in o.split(",")] if o else None, {int(re.search(r"-(\d+)\.mp4$", f)[1]): f for f in glob.glob(d + "/**/*.mp4", recursive=True)}))
    P = plan(total, runs); cmd = ["ffmpeg", "-nostdin", "-y", "-loglevel", "error"]
    for f, _, _ in P: cmd += ["-i", f]
    g = "".join(f"[{i}:v]settb=1/30,setpts=N,trim=start_frame={a}:end_frame={z},setpts=PTS-STARTPTS[p{i}];" for i, (_, a, z) in enumerate(P)) + "".join(f"[p{i}]" for i in range(len(P))) + f"concat=n={len(P)}:v=1,settb=1/30,setpts=N,tpad=stop=3:stop_mode=clone,fps=30,format=yuv420p[v]"  # older ffmpeg versions lose the last frame without the padding
    subprocess.run(cmd + ["-i", sound, "-filter_complex", g, "-map", "[v]", "-frames:v", str(total), "-map", f"{len(P)}:a", "-c:v", "libx264", "-preset", os.environ.get("PRESET", "medium"), "-b:v", "7000k", "-maxrate", "9500k", "-bufsize", "14000k", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", out], capture_output=True, text=True, check=True).stdout.strip().strip(","))
    if n != total: raise SystemExit(f"STOP: {n} of {total} frames")
    print(f"Joined {len(P)} parts, {n} frames")


if __name__ == "__main__": main(*sys.argv[1:])
