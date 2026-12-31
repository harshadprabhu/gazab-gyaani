#!/usr/bin/env python3
"""Drawn pieces and the finished sound become one video.
usage: join.py SECONDS SOUND.m4a OUT.mp4 DIR[=142:283,1264:1418] [DIR=... ...]
       join.py parts SECONDS MACHINE|missing DIR [142:283,...]      says which parts (number, first frame, last + 1) that machine draws, for tools/piece.sh
Each DIR holds the parts of one drawing run (x-00of72.mp4 to x-71of72.mp4), each =part the frames that run drew ("only" in video/fast.json).
DIR=@99.47@701:1090:483,...  takes frames 701 to 1089 of a drawing that was 99.47 s long and puts them at frame 483: scenes kept when a video is made shorter
(=@55.29/0:483,900:990@... when that drawing had only those frames).
DIR may also be one finished video (.mp4), to change only some frames of it. A later DIR wins over an earlier one; a frame nobody drew stops the work. Needs ffmpeg."""
import glob, os, re, subprocess, sys
N = 72; MACHINES = 18


def spans(total, only=None):
    """Frames (first, last + 1) of each of the 72 parts."""
    r = only or [(0, total)]; k = N // len(r)
    return [(s + (e - s) * (p % k) // k, s + (e - s) * (p % k + 1) // k) for p in range(N) for s, e in [r[min(p // k, len(r) - 1)]]]


def plan(total, runs):
    """runs: [(only, {piece number: file})], for a drawing of another length [((its frames, [(first, last + 1, new first)], its own "only"), files)]. Returns [(file, first frame inside it, last + 1)]."""
    own = [None] * total
    for only, files in runs:
        if isinstance(files, str): own = [(files, f) for f in range(total)]; continue  # a whole finished video
        if isinstance(only, tuple):
            old = [None] * only[0]
            for p, (a, z) in enumerate(spans(only[0], only[2])):
                if p in files: old[a:z] = [(files[p], f - a) for f in range(a, z)]
            for a, z, n in only[1]: own[n:n + z - a] = old[a:z]
            continue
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


def frames(o):
    if o and o[0] == "@": _, sec, m = o.split("@"); sec, _, drew = sec.partition("/"); return int(float(sec) * 30), [tuple(map(int, x.split(":"))) for x in m.split(",")], frames(drew)
    return [tuple(map(int, x.split(":"))) for x in o.split(",")] if o else None
def number(f): return int(re.search(r"-(\d+)of%d\.mp4$" % N, f)[1])
def found(d): return {number(f): f for f in glob.glob(d + "/**/*of%d.mp4" % N, recursive=True)}


def share(total, machine, have=(), only=None):
    """The parts one machine draws ("missing": any), without those that are there already."""
    want = [p for p in (range(N) if machine == "missing" else range(int(machine), N, MACHINES)) if p not in have]
    return [(p, *spans(total, only)[p]) for p in want]


def main(sec, sound, out, *dirs):
    total = int(float(sec) * 30); runs = []
    for d in dirs:
        d, _, o = d.partition("="); runs.append((frames(o), d if d.endswith(".mp4") else found(d)))
    P = plan(total, runs); cmd = ["ffmpeg", "-nostdin", "-y", "-loglevel", "error"]
    for f, _, _ in P: cmd += ["-i", f]
    g = "".join(f"[{i}:v]settb=1/30,setpts=N,trim=start_frame={a}:end_frame={z},setpts=PTS-STARTPTS[p{i}];" for i, (_, a, z) in enumerate(P)) + "".join(f"[p{i}]" for i in range(len(P))) + f"concat=n={len(P)}:v=1,settb=1/30,setpts=N,tpad=stop=3:stop_mode=clone,format=yuv420p[v]"  # older ffmpeg versions lose a frame without the padding, and with fps or a frame rate here
    pic = out + ".picture.mp4"  # the picture first, then the sound: in one step older ffmpeg versions stop the sound too early
    subprocess.run(cmd + ["-filter_complex", g, "-map", "[v]", "-frames:v", str(total), "-vsync", "passthrough", "-c:v", "libx264", "-preset", os.environ.get("PRESET", "medium"), "-b:v", "7000k", "-maxrate", "9500k", "-bufsize", "14000k", pic], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", pic, "-i", sound, "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", out], check=True); os.remove(pic)
    packets = lambda f: subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "a", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout.strip().strip(",")
    if packets(out) != packets(sound): raise SystemExit("STOP: a part of the sound is missing")
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", out], capture_output=True, text=True, check=True).stdout.strip().strip(","))
    if n != total: raise SystemExit(f"STOP: {n} of {total} frames")
    print(f"Joined {len(P)} parts, {n} frames")


if __name__ == "__main__":
    if sys.argv[1] == "parts": [print(*x) for x in share(int(float(sys.argv[2]) * 30), sys.argv[3], found(sys.argv[4]), frames((sys.argv + [""])[5]))]
    else: main(*sys.argv[1:])
