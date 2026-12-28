# Original baraat track made in code: dhol, tasha, claps and a brass-band style tune (no samples, nothing copied).
# Goes silent for script lines marked "mute" (space has no air). Also writes the sound effects.
# usage: baraat_music.py script.json bounds.json total_secs music.wav sfx.wav
import json, sys, numpy as np, soundfile as sf
S = json.load(open(sys.argv[1])); B = [[a + .3, b + .3] for a, b in json.load(open(sys.argv[2]))]; T = float(sys.argv[3]); SR = 48000; N = int(T * SR)
ST = [0.0] + [b[0] - .12 for b in B[1:]] + [T]; rng = np.random.default_rng(4); out = np.zeros(N); beat = 60 / 105
def add(o, x, t, g):
    i = int(t * SR)
    if 0 <= i < N: e = min(N, i + len(x)); o[i:e] += g * x[:e - i]
def ax(d): return np.arange(int(d * SR)) / SR
def dha(p=1.): x = ax(.34); return np.sin(2 * np.pi * (62 * p * x + 2.2 * (1 - np.exp(-x * 26)))) * np.exp(-x / .11) + .25 * rng.standard_normal(len(x)) * np.exp(-x / .006)
def ta(): x = ax(.12); n = rng.standard_normal(len(x)); n -= np.convolve(n, np.ones(6) / 6, 'same'); return (.6 * n + .7 * np.sin(2 * np.pi * 415 * x) + .3 * np.sin(2 * np.pi * 690 * x)) * np.exp(-x / .022)
def clap(): x = ax(.16); n = rng.standard_normal(len(x)); return (n - np.convolve(n, np.ones(9) / 9, 'same')) * np.exp(-x / .035)
def brass(f, d):
    x = ax(d); v = 1 + .006 * np.sin(2 * np.pi * 5.8 * x) * np.minimum(1, x / .15); ph = 2 * np.pi * np.cumsum(f * v) / SR
    y = sum(np.sin(k * ph) / k ** (1.15 + .5 * np.exp(-x / .05)) for k in range(1, 11)); return y * np.minimum(1, x / .018) * np.minimum(1, (d - x) / .05)
sc = {'S': 293.66, 'r': 329.63, 'g': 349.23, 'G': 369.99, 'm': 392., 'P': 440., 'd': 493.88, 'n': 523.25, 'N': 587.33}
tune = [("P", 1), ("P", .5), ("d", .5), ("n", 1), ("d", 1), ("P", .5), ("m", .5), ("G", 1), ("m", .5), ("P", .5), ("r", 1), ("G", .5), ("G", .5), ("m", .5), ("G", .5), ("r", 1), ("S", 1), ("P", .5), ("P", .5), ("N", 1), ("d", .5), ("P", .5), ("m", 1), ("G", .5), ("r", .5), ("S", 1)]
M = S.get("music", {}); K = int(M.get("tune", 0)); KEY = 2 ** ([0, 3, -2, 5, 1][K % 5] / 12)
if K:  # comedy tunes: written here, picked by script.json "music": {"tune": 1..4}
    tune = [None,
        [("S", .5), ("m", .5), ("P", 1), ("m", .5), ("P", .5), ("d", 1), ("P", .5), ("m", .5), ("G", .5), ("m", .5), ("r", 2), ("S", .5), ("r", .5), ("G", 1), ("m", .5), ("G", .5), ("r", 1), ("S", .5), ("S", .5), ("P", .5), ("P", .5), ("S", 2)],
        [("P", .5), ("P", .5), ("m", .5), ("P", .5), ("n", 1), ("P", 1), ("m", .5), ("g", .5), ("m", .5), ("P", .5), ("g", 1), ("S", 1), ("g", .5), ("m", .5), ("P", 1), ("n", .5), ("P", .5), ("m", 1), ("g", .5), ("r", .5), ("S", 1), ("S", 2)],
        [("N", .5), ("d", .5), ("P", .5), ("d", .5), ("P", 1), ("G", 1), ("P", .5), ("G", .5), ("r", .5), ("G", .5), ("S", 2), ("r", .5), ("G", .5), ("P", 1), ("d", .5), ("N", .5), ("d", 1), ("P", .5), ("G", .5), ("r", 1), ("S", 2)],
        [("S", .5), ("S", .5), ("G", .5), ("P", .5), ("N", 1), ("P", 1), ("d", .5), ("P", .5), ("m", .5), ("G", .5), ("m", 2), ("r", .5), ("r", .5), ("m", .5), ("d", .5), ("P", 1), ("G", 1), ("m", .5), ("G", .5), ("r", .5), ("P", .5), ("S", 2)]][(K - 1) % 4 + 1]
    def brass(f, d):  # plucked string or whistle instead of the wedding band
        x = ax(d)
        if K % 2: return sum(np.sin(2 * np.pi * f * k * x * (1 + .0004 * k * k)) / k * np.exp(-x * (3 + 1.6 * k)) for k in range(1, 9)) * 1.9 * np.minimum(1, x / .004)
        v = 1 + .008 * np.sin(2 * np.pi * 5.5 * x) * np.minimum(1, x / .12); ph = 2 * np.pi * np.cumsum(2 * f * v) / SR; return (np.sin(ph) + .18 * np.sin(2 * ph)) * 1.3 * np.minimum(1, x / .03) * np.minimum(1, (d - x) / .05)
t = 0; bar = 0
while t < T:  # swung chaal: DHA . na na | na DHA . na
    for k, h in enumerate(["D", "t", "t", "D", "t", "D", "t", "t"]):
        u = t + (k // 2) * beat + (k % 2) * beat * .62 + rng.normal(0, .004); add(out, ta() if h == "t" else dha(), u, .42 if h == "t" else .95)
        if h == "D": add(out, ta(), u, .28)
    for k in (1, 3): add(out, clap(), t + k * beat, .4)
    if bar % 4 == 3:
        for k in range(6): add(out, ta(), t + 3 * beat + k * beat / 6, .3 + .05 * k)
    t += 4 * beat; bar += 1
u = 0; i = 0
while u < T:
    n, d = tune[i % len(tune)]; i += 1; x = brass(sc[n] * KEY, d * beat * .94); add(out, x, u, .13); add(out, brass(sc[n] * KEY / 2, d * beat * .94), u, .08); u += d * beat
fx = np.zeros(N)
def whoosh(): x = ax(.42); n = rng.standard_normal(len(x)); return np.convolve(n, np.ones(14) / 14, 'same') * np.sin(np.pi * x / .42) ** 2
def pop(): x = ax(.14); return np.sin(2 * np.pi * (260 + 520 * x / .14) * x) * np.exp(-x / .045)
def boom(): x = ax(.8); return np.sin(2 * np.pi * (45 * x + 3 * (1 - np.exp(-x * 14)))) * np.exp(-x / .22)
for k in range(1, len(S["lines"])):
    if not S["lines"][k].get("mute"): add(fx, whoosh(), ST[k] - .16, 1.6)
for k, l in enumerate(S["lines"]):
    for a in l.get("pops", []): add(fx, pop(), ST[k] + a, .8); add(fx, boom(), ST[k] + a, .55)
g = np.ones(N)
for k, l in enumerate(S["lines"]):
    if l.get("mute"): g[int(ST[k] * SR):int(ST[k + 1] * SR)] = 0  # a hard cut: that is the joke
g = np.convolve(g, np.ones(480) / 480, 'same'); g[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))
out *= g; fx *= g; sf.write(sys.argv[4], out / np.abs(out).max() * .9, SR); sf.write(sys.argv[5], fx / np.abs(fx).max() * .9, SR)
