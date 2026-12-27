# Original sound effects synced to the scenes: a whoosh at each scene change, a soft pop when a big title lands.
# usage: sfx.py script.json bounds.json total_secs out.wav   (same timing rules as render.py)
import json, sys, numpy as np, soundfile as sf
S = json.load(open(sys.argv[1])); B = json.load(open(sys.argv[2])); T = float(sys.argv[3]); SR = 48000
if S.get("animation") == "calm":
    sf.write(sys.argv[4], np.zeros(int(T * SR)), SR); sys.exit()
VB = [[a + 0.3, b + 0.3] for a, b in B]
ST = [0.0] + [VB[k][0] - 0.12 for k in range(1, len(VB))] + [T]
N = int(T * SR); out = np.zeros(N); rng = np.random.default_rng(5)
def add(sig, t0, g):
    s = int(t0 * SR)
    if 0 <= s < N: e = min(N, s + len(sig)); out[s:e] += g * sig[:e - s]
def whoosh(d=0.45):
    n = int(d * SR); x = np.arange(n) / SR; w = rng.standard_normal(n)
    # sweep a simple band of noise up then down
    env = np.sin(np.pi * x / d) ** 2; k = np.exp(-((x - d * 0.55) / (d * 0.3)) ** 2)
    lp = np.convolve(w, np.ones(12) / 12, 'same'); hp = w - np.convolve(w, np.ones(3) / 3, 'same')
    return (lp * (1 - k) + hp * k * 0.6) * env
def pop():
    n = int(0.12 * SR); x = np.arange(n) / SR
    return np.sin(2 * np.pi * (900 - 500 * x / 0.12) * x) * np.exp(-x / 0.03)
for k in range(1, len(S["lines"])):
    add(whoosh(), ST[k] - 0.15, 0.5)
for k, ln in enumerate(S["lines"]):
    sc = ln.get("scene", {}); dur = ST[k + 1] - ST[k]
    if sc.get("title"): add(pop(), ST[k] + sc.get("title_at", 0) * dur + 0.12, 0.35)
    for l2 in sc.get("lines", []):
        if l2.get("size") in ("big", "huge", "mid"): add(pop(), ST[k] + l2.get("at", 0) * dur + 0.12, 0.35)
out /= max(1e-6, np.abs(out).max()); sf.write(sys.argv[4], out * 0.8, SR)
