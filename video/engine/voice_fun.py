# Expressive voices for the "what if" comedies: a storyteller plus a different voice for each character.
# Chatterbox Multilingual v3 (MIT licence, runs without a graphics card). Each voice starts from a short clip:
# made here with Supertonic, or a real person's own clip in VOICE_DIR/<name>.wav (never kept in this public repo).
# Every line is heard back with speech recognition; a badly spoken one is said again, and the best try is kept.
# usage: voice_fun.py SUPERTONIC_DIR CHATTERBOX_DIR WHISPER_DIR script.json out.wav [part parts]
import difflib, json, os, re, sys, tempfile, unicodedata
import numpy as np, soundfile as sf, librosa, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tail import ended
ST, CB, WH, SJ, OUT = sys.argv[1:6]; PART, PARTS = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (0, 1)
S = json.load(open(SJ)); SR = 24000; V = S.get("voice", {}); GAP = min(.15, float(V.get("gap_ms", 150)) / 1000)  # between lines; the voice's own fading end comes on top
# who: (Supertonic speaker, how expressive, how much younger (+) or older (-) the starting clip is made, in semitones)
WHO = {"narrator": (7, .75, 0), "driver": (8, .9, 0), "uncle": (6, .9, 0), "mummy": (1, .95, 0), "aunty": (3, .9, 0), "boy": (8, .65, 2), "kid": (3, .9, 3.5), "dada": (9, .8, -1), "fufaji": (6, 1.0, -1.5), "scientist": (2, .8, 0), "girl": (4, .85, 1)}
PROMPT = {"m": "अरे वाह! ये तो कमाल हो गया! सुनो सुनो, आज मैं तुम्हें एक मज़ेदार बात बताता हूँ। क्या तुमने कभी सोचा है, ऐसा भी हो सकता है?", "f": "अरे वाह! ये तो कमाल हो गया! सुनो सुनो, आज मैं तुम्हें एक मज़ेदार बात बताती हूँ। क्या तुमने कभी सोचा है, ऐसा भी हो सकता है?"}


def parts(line):  # "say": [["mummy", "धनिया लाए?"], ...] or just "hi" for the storyteller
    return [(p + [None])[:3] for p in line["say"]] if line.get("say") else [["narrator", line["hi"], line.get("feel")]]


def plain(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s) if c != "\u093c")
    return re.sub(r"[^\u0900-\u0963\u0966-\u096fa-z0-9]", "", s.lower().replace("ँ", "ं"))


def tidy(x):  # trim the silence but let the last sound ring out, shorten long pauses, same loudness for every voice
    x = np.asarray(x, np.float32); e = librosa.feature.rms(y=x, frame_length=960, hop_length=240)[0]; m = e.max(); v = np.where(e > m * .035)[0]; end = v[-1]
    while end + 1 < len(e) and end < v[-1] + 26 and e[end + 1] > m * .008: end += 1  # follow the fading end of the last word
    x = x[max(0, v[0] - 4) * 240:(end + 6) * 240]; q = np.array([np.sqrt(np.mean(x[i:i + 240] ** 2)) for i in range(0, len(x), 240)]) < m * .02; out = []; i = 0
    while i < len(q):
        j = i
        while j < len(q) and q[j] == q[i]: j += 1
        s = x[i * 240:j * 240]
        if q[i] and j - i > 15 and i and j < len(q):  # a comma is .15 seconds, not half a second; joined softly so that no edge is heard
            n = 15 * 240; k = n // 2; w = np.linspace(0, 1, k, dtype=np.float32); s = np.concatenate([s[:n - k], s[n - k:n] * (1 - w) + s[-k:] * w])
        out.append(s); i = j
    x = np.concatenate(out); x = x * (.11 / (np.sqrt(np.mean(x ** 2)) + 1e-6)); x = np.tanh(x * 1.1) / 1.1
    a, z = int(.012 * SR), min(len(x) // 3, int(.11 * SR)); x[:a] *= np.linspace(0, 1, a); x[-z:] *= np.cos(np.linspace(0, np.pi / 2, z)) ** 2; return x


def main():
    torch.set_num_threads(max(1, (os.cpu_count() or 4) // PARTS)); load = torch.load; torch.load = lambda *a, **k: load(*a, **{**k, "map_location": "cpu"})
    import sherpa_onnx
    from faster_whisper import WhisperModel
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_local(CB, torch.device("cpu")); ear = WhisperModel(WH, device="cpu", compute_type="int8", cpu_threads=2); st = ST.rstrip("/") + "/"; tmp = tempfile.mkdtemp()
    tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(supertonic=sherpa_onnx.OfflineTtsSupertonicModelConfig(duration_predictor=st + "duration_predictor.int8.onnx", text_encoder=st + "text_encoder.int8.onnx", vector_estimator=st + "vector_estimator.int8.onnx", vocoder=st + "vocoder.int8.onnx", tts_json=st + "tts.json", unicode_indexer=st + "unicode_indexer.bin", voice_style=st + "voice.bin"), num_threads=2)))

    def simple(text, sid, speed=1.05):
        g = sherpa_onnx.GenerationConfig(); g.sid = sid; g.num_steps = 16; g.speed = speed; g.extra["lang"] = "hi"; a = tts.generate(text, g)
        return librosa.resample(np.array(a.samples, np.float32), orig_sr=a.sample_rate, target_sr=SR)

    def clip(who):
        own = os.path.join(os.environ.get("VOICE_DIR", "/nonexistent"), who + ".wav")
        if os.path.exists(own): return own
        p = f"{tmp}/{who}.wav"
        if not os.path.exists(p): sid = WHO[who][0]; sf.write(p, simple(PROMPT["f" if sid < 5 else "m"], sid, 1.05 / 2 ** (WHO[who][2] / 12)), round(SR * 2 ** (WHO[who][2] / 12)))  # a younger or older starting clip; the finished voice is never bent
        return p

    def score(x, text):
        s, _ = ear.transcribe(librosa.resample(x, orig_sr=SR, target_sr=16000), language="hi", beam_size=2, condition_on_previous_text=False)
        h = " ".join(a.text for a in s); return difflib.SequenceMatcher(None, plain(text), plain(h)).ratio() - (0 if ended(text, h) else .3)  # a take without its last word is said again
    todo = [(i, j, p) for i, l in enumerate(S["lines"]) for j, p in enumerate(parts(l))]
    for i, j, (who, text, feel) in todo[PART::PARTS]:
        if os.environ.get("KEEP") and os.path.exists(f"{OUT}.{i}.{j}.npy"): continue  # said already
        sid, ex, _ = WHO[who]; best = (-1, None); ex = feel or ex
        for k in range(3):
            torch.manual_seed(100 * i + 10 * j + k)
            x = tidy(m.generate(text, language_id="hi", audio_prompt_path=clip(who), exaggeration=max(.5, ex - .15 * k), cfg_weight=.4, temperature=.75)[0].numpy()); sec = len(x) / SR
            q = score(x, text) - max(0, sec - len(text) * .115 - .8) * .3
            if q > best[0]: best = (q, x)
            if q > .8: break
        if best[0] < .5: best = (best[0], tidy(simple(text, sid, 1.1)))  # still unclear: the plain voice says it
        x = best[1]
        np.save(f"{OUT}.{i}.{j}.npy", x); print(f"line {i + 1}.{j + 1} {who} {len(x) / SR:.1f}s clear {best[0]:.2f} tries {k + 1}", flush=True)


def laugh(line, j):
    """Seconds the talk waits after spoken part j, because the public laughs there: "fx": [{"is": "laugh", "on": j, "after": true}] or "laughbig"."""
    return max([{"laugh": 1.7, "laughbig": 2.6}.get(x["is"], 0) for x in line.get("fx", []) if x.get("on") == j and x.get("after")] or [0])


def beat(line, j):
    """Seconds of silence just before spoken part j, so that the punch lands: "beat": {"1": 0.35}."""
    return float(line.get("beat", {}).get(str(j), 0))


def mouth(x):  # loudness of the voice, 30 values a second, 0 = closed, 1 = wide open
    n = SR // 30; e = np.array([np.sqrt(np.mean(x[i:i + n] ** 2)) for i in range(0, len(x), n)]); e = np.clip((e / (np.percentile(e, 90) + 1e-6) - .12) / .95, 0, 1)
    e = np.maximum(e, np.r_[0, e[:-1]] * .5); e = np.convolve(np.pad(e, 1, mode='edge'), [.22, .56, .22], 'valid'); return [round(float(v), 2) for v in e]


def join():
    out, B, t = [], [], 0.; n = len(S["lines"]); said = []  # said: who speaks when, and how wide the mouth is open 30 times a second
    for i, l in enumerate(S["lines"]):
        a = t; P = parts(l)
        for j in range(len(P)):
            x = np.load(f"{OUT}.{i}.{j}.npy"); out.append(x); said.append({"line": i, "who": P[j][0], "text": P[j][1], "a": round(t, 3), "b": round(t + len(x) / SR, 3), "open": mouth(x)}); t += len(x) / SR
            if j < len(P) - 1: z = np.zeros(int((max(.1, laugh(l, j)) + beat(l, j + 1)) * SR), np.float32); out.append(z); t += len(z) / SR
        B.append([t0 := round(a, 3), round(t, 3)]); z = np.zeros(int(SR * (max(GAP if i < n - 1 else .6, laugh(l, len(P) - 1)) + float(l.get("after", 0)))), np.float32); out.append(z); t += len(z) / SR
    sf.write(OUT, np.concatenate(out), SR); json.dump(B, open(OUT + ".bounds.json", "w")); json.dump(said, open(OUT + ".said.json", "w"), ensure_ascii=False); print("voice seconds", round(t, 2), "lines", n)


if __name__ == "__main__":
    join() if PART < 0 else main()
