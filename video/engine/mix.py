# Mix voice (delayed 0.3 s) with music ducked under it. usage: mix.py voice48k.wav music.wav total_secs out.wav [sfx.wav]
import sys, numpy as np, soundfile as sf
v, sr = sf.read(sys.argv[1]); m, sr2 = sf.read(sys.argv[2]); T = float(sys.argv[3]); assert sr == sr2 == 48000
if v.ndim > 1: v = v.mean(1)
if m.ndim > 1: m = m.mean(1)
N = int(T * sr); voice = np.zeros(N); s = int(0.3 * sr); voice[s:s + len(v)] = v[:N - s]
mus = np.zeros(N); mus[:min(N, len(m))] = m[:N]
voice /= np.abs(voice).max() + 1e-9
env = np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same')  # 100 ms envelope
duck = 1 - 0.6 * np.clip(env / 0.05, 0, 1)
duck = np.convolve(duck, np.ones(33600) / 33600, 'same')  # .7 s, so the music does not jump up in every small pause
out = 0.85 * voice + 0.30 * mus * duck
if len(sys.argv) > 5:
    fx, _ = sf.read(sys.argv[5]); fx = fx.mean(1) if fx.ndim > 1 else fx
    f2 = np.zeros(N); f2[:min(N, len(fx))] = fx[:N]; out += 0.22 * f2
out /= max(1.0, np.abs(out).max() / 0.98)
sf.write(sys.argv[4], np.stack([out, out], 1), sr)
