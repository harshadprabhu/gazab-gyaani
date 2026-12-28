# Voice with Supertonic 3 (sherpa-onnx), male speaker 6, normal pace: Hindi, or English when the script says lang "en".
# usage: voice.py MODEL_DIR script.json out.wav
import sys, json, numpy as np, soundfile as sf, sherpa_onnx
md = sys.argv[1].rstrip('/') + '/'
S = json.load(open(sys.argv[2])); out = sys.argv[3]
LANG = S.get("lang", "hi")
V = S.get("voice", {}); SID = int(V.get("sid", 6)); SPD = float(V.get("speed", 1.0))
GAP = float(V.get("gap_ms", 450)) / 1000; MAXGAP = float(V.get("max_inner_gap", 0.3))
cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(supertonic=sherpa_onnx.OfflineTtsSupertonicModelConfig(
    duration_predictor=md + "duration_predictor.int8.onnx", text_encoder=md + "text_encoder.int8.onnx",
    vector_estimator=md + "vector_estimator.int8.onnx", vocoder=md + "vocoder.int8.onnx", tts_json=md + "tts.json",
    unicode_indexer=md + "unicode_indexer.bin", voice_style=md + "voice.bin"), num_threads=4, provider="cpu"))
tts = sherpa_onnx.OfflineTts(cfg)
def gen(text):
    g = sherpa_onnx.GenerationConfig(); g.sid = SID; g.num_steps = 12; g.speed = SPD; g.extra["lang"] = LANG
    a = tts.generate(text, g); return np.array(a.samples, np.float32), a.sample_rate
def squeeze(a, sr, thr_db=-40):
    hop = int(0.01 * sr); n = len(a) // hop
    e = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    voiced = 20 * np.log10(e / (e.max() + 1e-9)) > thr_db
    idx = np.where(voiced)[0]
    if len(idx) == 0: return a
    s0 = max(0, idx[0] - 2); a = a[s0 * hop:min(len(a), (idx[-1] + 4) * hop)]; voiced = voiced[s0:]
    keep = np.ones(len(a), bool); i = 0
    while i < len(voiced):
        if not voiced[i]:
            j = i
            while j < len(voiced) and not voiced[j]: j += 1
            run = (j - i) * hop / sr
            if run > MAXGAP:
                cut = int((run - MAXGAP) * sr); s = i * hop + int(MAXGAP * sr / 2); keep[s:s + cut] = False
            i = j
        else: i += 1
    return a[keep]
chunks, bounds, t, sr = [], [], 0.0, 24000
lines = [l["speak_en"] if LANG == "en" else l["hi"] for l in S["lines"]]
for i, l in enumerate(lines):
    a, sr = gen(l); a = squeeze(a, sr); a = a / (np.abs(a).max() + 1e-6) * 0.9
    f = int(0.008 * sr); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    gap = np.zeros(int(sr * ((GAP if i < len(lines) - 1 else 0.6) + float(S["lines"][i].get("after", 0)))), np.float32)  # "after": extra silence for a joke
    bounds.append([t, t + len(a) / sr]); t += (len(a) + len(gap)) / sr; chunks += [a, gap]
sf.write(out, np.concatenate(chunks), sr); json.dump(bounds, open(out + '.bounds.json', 'w'))
print("voice seconds", round(t, 2), "lines", len(lines))
