"""The voice maker often goes on after the last word: hiss, breath, clicks, up to two seconds and as loud as the voice (owner, 31 December 2026: "really disturbing").
This ends every spoken piece just after its last real word. Whisper hears when each word ends; the script says which word is the last one.
usage: tail.py WHISPER_DIR script.json OUT.wav     (the pieces OUT.wav.<line>.<part>.npy of voice_fun.py; before tight.py and the joining)"""
import difflib, json, os, re, sys, unicodedata
import numpy as np
SR = 24000; H = 240


def plain(s): return re.sub(r"[^\u0900-\u0963\u0966-\u096fa-z0-9]", "", "".join(c for c in unicodedata.normalize("NFD", s) if c != "\u093c").lower().replace("ँ", "ं"))


SOFT = str.maketrans("खघछझठढथधफभषशणईऊँं", "कगचजटडतदपबसSनइउ  ".replace("S", "स"))  # the ear mixes these up: "dhi" heard as "di" is still the last word


def like(a, b): return difflib.SequenceMatcher(None, plain(a).translate(SOFT), plain(b).translate(SOFT), autojunk=False).ratio()


SOUNDS = {c: str(i) for i, g in enumerate(("कखगघ", "चछजझशषस", "टठडढतथदध", "पफबभव", "नणमङञ", "रल", "य")) for c in g}  # letters the ear mixes up count as one


def bones(s): return "".join(SOUNDS.get(c, "") for c in unicodedata.normalize("NFD", s))


def ended(text, heard):
    """Is the last word of the text really there at the end of what was heard? (Owner, 31 December 2026: "thandak" was cut away as if it were noise.)"""
    w = re.findall(r"[\u0900-\u0963]+", text); b = "" if w else "-"
    while w and len(b) < 2: b = bones(w.pop()) + b
    h = bones(heard)[-len(b) - 3:]
    return b == "-" or max([difflib.SequenceMatcher(None, b, h[i:i + n], autojunk=False).ratio() for i in range(len(h)) for n in range(1, len(b) + 2)] or [0]) >= .6


def last_word(words, text):
    """Second at which the script's last word ends. words: [(word, end)]. Words that the script does not have come after it and do not count."""
    best = max(range(1, len(words) + 1), key=lambda k: (round(like(text, "".join(w for w, _ in words[:k])), 3), -k)); return words[best - 1][1]


def cut(x, at):
    """x ends just after second `at`: at the first quiet moment behind it, or very soon if noise follows at once."""
    if len(x) / SR - at < .2: return x  # the word simply fades out
    e = np.array([np.sqrt(np.mean(x[i:i + H] ** 2)) for i in range(0, len(x), H)]); top = np.percentile(e, 90); a = int(at * 100); k = next((i for i in range(max(0, a - 3), min(len(e), a + 20)) if e[i] < top * .07), None)
    n = min(len(x), ((a + 6) if k is None else k + 2) * H); y = x[:n].astype(np.float32).copy(); m = min(n, 5 * H)
    if n < len(x): y[-m:] *= np.linspace(1, 0, m, dtype=np.float32) ** 1.5
    return y


def main(wh, script, out):
    import librosa
    from faster_whisper import WhisperModel
    ear = WhisperModel(wh, device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", 4))); gone = 0
    only = os.environ.get("ONLY")  # "8.0" = just that piece
    for i, l in enumerate(json.load(open(script))["lines"]):
        for j, (_, text, *_) in enumerate(l.get("say") or [["narrator", l["hi"]]]):
            if only and only != f"{i}.{j}": continue
            f = f"{out}.{i}.{j}.npy"; x = np.load(f).astype(np.float32); s, _ = ear.transcribe(librosa.resample(x, orig_sr=SR, target_sr=16000), language="hi", beam_size=2, word_timestamps=True, condition_on_previous_text=False)
            w = [(z.word, z.end) for g in s for z in g.words]
            if not w: print(f"{i}.{j} heard nothing, left as it is"); continue
            q = like(text, "".join(a for a, _ in w)); y = cut(x, last_word(w, text)); d = (len(x) - len(y)) / SR
            if q < .5: print(f"{i}.{j} not clear ({q:.2f}), left as it is"); continue
            if d > .03 and not ended(text, "".join(a for a, _ in w)): print(f"{i}.{j} last word not heard, nothing cut: {text[-22:]} | {''.join(a for a, _ in w)[-22:]}"); continue
            if d > .03: gone += d; np.save(f, y * (.11 / np.sqrt(np.mean(y ** 2)))); print(f"{i}.{j} {len(x) / SR:.2f} -> {len(y) / SR:.2f}  {text[-22:]} | {''.join(a for a, _ in w)[-22:]}", flush=True)
    print(f"noise after words taken away: {gone:.1f} s")


if __name__ == "__main__": main(*sys.argv[1:4])
