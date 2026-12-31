"""Check one finished video before it may be approved. usage: check_video.py SCRIPT.json VIDEO.mp4 SHEET.jpg
Prints what was measured, then OK or PROBLEM. Needs ffmpeg, and faster-whisper with the model in ~/.cache/gg/whisper-small (WHISPER=dir).
A person or Claude must still look at the sheet: this can't see a wrong picture.
"""
import difflib, json, os, re, subprocess, sys


def ff(*a): return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *a], capture_output=True, text=True).stderr


def norm(t): return re.sub(r"[^\w\u0900-\u097f]", "", t.replace("़", "").replace("ँ", "ं").lower())


def noise(video, sr=24000):
    """Bursts of hiss about as loud as the voice, .22 s or longer: the voice maker's rubbish after a last word (video/engine/tail.py takes it away)."""
    import numpy as np
    x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", video, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout, np.float32); k = len(x) // 480 - 2; w = np.hanning(960); f = np.fft.rfftfreq(960, 1 / sr); b = (f > 300) & (f < 11000)
    X = np.abs(np.fft.rfft(np.stack([x[i * 480:i * 480 + 960] * w for i in range(k)]))) ** 2 + 1e-12; ref = np.percentile(10 * np.log10(X.sum(1)), 80); bad = (np.exp(np.log(X[:, b]).mean(1)) / X[:, b].mean(1) > .18) & (10 * np.log10(X[:, f > 5000].sum(1)) > ref - 22); out = []; i = 0
    while i < k:
        if not bad[i]: i += 1; continue
        j = i
        while j < k and bad[j:j + 4].any(): j += 1
        if j - i >= 11: out.append(round(i * .02, 1))
        i = max(j, i + 1)
    return out


def main(script, video, sheet):
    s = json.load(open(script)); bad = []
    i = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate", "-of", "json", video], capture_output=True, text=True, check=True).stdout)
    sec = float(i["format"]["duration"]); v = next(x for x in i["streams"] if x["codec_type"] == "video")
    if (v["width"], v["height"]) != (1080, 1920) or not 25 <= sec <= 170: bad.append(f"size {v['width']}x{v['height']}, {sec:.0f} s")
    from concurrent.futures import ThreadPoolExecutor  # picture and speech checks side by side
    look = ThreadPoolExecutor(1).submit(ff, "-threads", "2", "-i", video, "-vf", "scale=270:-1,blackdetect=d=0.3:pix_th=0.05,freezedetect=n=0.0005:d=1.5", "-af", "silencedetect=n=-45dB:d=2.2,ebur128", "-f", "null", "-")
    from faster_whisper import WhisperModel
    m = WhisperModel(os.environ.get("WHISPER", os.path.expanduser("~/.cache/gg/whisper-small")), device="cpu", compute_type="int8", cpu_threads=2)
    heard = norm(" ".join(x.text for x in m.transcribe(video, language="hi", beam_size=1, vad_filter=True, temperature=0, condition_on_previous_text=False, no_repeat_ngram_size=3)[0])); scores = []
    e = look.result(); loud = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
    for w in ("black_start", "freeze_start", "silence_start"):
        t = re.findall(w + r":\s*([\d.]+)", e)
        if t: bad.append(f"{w[:-6]} at {', '.join(t[:5])} s")
    h = noise(video)
    if h: bad.append("hiss or noise at " + ", ".join(map(str, h[:8])) + " s")
    if not -17 <= loud <= -12: bad.append(f"loudness {loud}")
    said = [{"id": l["id"] + (f"/{p[0]}{n}" if l.get("say") else ""), "hi": p[1] if l.get("say") else l["hi"]} for l in s["lines"] for n, p in enumerate(l.get("say") or [[None, l["hi"]]])]  # every voice by itself
    for l in said:  # how much of each line is heard, in order of its letters
        want = norm(l["hi"]); b = difflib.SequenceMatcher(None, heard, want, autojunk=False).get_matching_blocks()
        scores.append((round(sum(x.size for x in b if x.size > 1) / max(1, len(want)), 2), l["id"]))
    shown = [f"{l['id']}: {k}" for l in s["lines"] for a in ((l.get("scene") or {}).get("cast") or []) for k in a if k.startswith("say")]
    if shown: bad.append("words shown but never spoken: " + ", ".join(shown))
    if min(scores)[0] < .55:  # the recogniser often skips words when it hears a whole video with music: listen again in short pieces
        import numpy as np
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
        bits = [norm(" ".join(x.text for x in m.transcribe(a[k:k + 144000], language="hi", beam_size=1, temperature=0, condition_on_previous_text=False, no_repeat_ngram_size=3)[0])) for k in range(0, len(a), 80000)]
        for n, (x, i) in enumerate(scores):
            if x >= .55: continue
            want = norm(next(l["hi"] for l in said if l["id"] == i))
            scores[n] = (max([x] + [round(sum(b.size for b in difflib.SequenceMatcher(None, h, want, autojunk=False).get_matching_blocks() if b.size > 1) / len(want), 2) for h in bits]), i)
    weak = [f"{i} {x}" for x, i in scores if x < .55]
    if weak: bad.append("unclear speech: " + ", ".join(weak))
    ff("-y", "-i", video, "-vf", f"fps=20/{sec:.2f},scale=216:-1,tile=10x2", "-frames:v", "1", sheet)
    print(f"{sec:.1f} s, {loud} LUFS, speech {sum(x for x, _ in scores) / len(scores):.2f} (lowest {min(scores)})"); print("PROBLEM: " + "; ".join(bad) if bad else "OK")
    return bool(bad)


if __name__ == "__main__": sys.exit(main(*sys.argv[1:4]))
