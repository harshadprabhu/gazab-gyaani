# Real sound effects: one for each thing that happens. The sounds are in video/sounds/ (made with Earshot, MIT, see its README).
# In the script a line has  "fx": [{"is": "horn", "on": 0, "plus": 0.2, "vol": 0.5, "cut": 2}]
#   "laugh" / "laughbig" with "on" and "after": true = the public laughs after that punch line. voice_fun.py leaves room for it, and it is never the same laugh twice in a row.
#   on: which spoken part of the line it belongs to (0 is the first); "after": true = when that part ends; plus: seconds later (or earlier, -); cut: seconds to keep.
# usage: effects.py script.json bounds.json said.json total_secs in.wav out.wav    (in.wav: the finished mix at 48 kHz, voice delayed by 0.3 s)
import json, os, subprocess, sys
import numpy as np, soundfile as sf
SHELF = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sounds")


def times(lines, bounds, said):
    """(name, start in seconds, volume, cut) of every effect."""
    out = []; turn = {"laugh": 0, "laughbig": 0}; kinds = {"laugh": 4, "laughbig": 3}; wait = {"laugh": 2.5, "laughbig": 3.6}  # like in a sitcom: people speak again while the last of the laugh fades out softly
    for i, l in enumerate(lines):
        parts = [x for x in said if x["line"] == i]
        for f in l.get("fx", []):
            if (k := f["is"]) in turn:
                turn[k] += 1; out.append((f"{k}{(turn[k] - 1) % kinds[k] + 1}", parts[f["on"]]["b"] + .3 - .04, f.get("vol", .62), wait[k])); continue
            p = parts[f["on"]] if "on" in f else {"a": bounds[i][0], "b": bounds[i][1]}
            out.append((f["is"], max(0, (p["b"] if f.get("after") else p["a"]) + .3 + f.get("plus", 0)), f.get("vol", .4), f.get("cut")))
    return out


def sound(name):  # always soft: no sharp hiss, no deep buzz
    raw = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", os.path.join(SHELF, name + ".ogg"), "-af", "highpass=f=90,lowpass=f=5500,lowpass=f=6500", "-ar", "48000", "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).copy(); return x / (np.abs(x).max() + 1e-9)


if __name__ == "__main__":
    s, b, w = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:4]); T = float(sys.argv[4]); y, sr = sf.read(sys.argv[5]); assert sr == 48000
    y = y if y.ndim > 1 else np.stack([y, y], 1); fx = np.zeros(len(y)); level = np.abs(y).max()
    for name, t, vol, cut in times(s["lines"], b, w):
        fun = name.startswith("laugh"); x = sound(name)[:int((cut if fun else min(cut or 2.5, 2.5)) * sr)]; n = min(len(x), int((.9 if fun else .12) * sr)); x[-n:] *= np.linspace(1, 0, n); m = int(.004 * sr); x[:m] *= np.linspace(0, 1, m)
        i = int(t * sr); e = min(len(fx), i + len(x)); fx[i:e] += x[:e - i] * vol
    env = np.convolve(np.abs(y.mean(1)), np.ones(4800) / 4800, "same"); fx *= 1 - .75 * np.clip(env / .05, 0, 1)  # well behind a voice
    y = y + (fx * level)[:, None]; sf.write(sys.argv[6], y / max(1, np.abs(y).max() / .98), sr); print("effects:", len(times(s["lines"], b, w)))
