"""Makes short sample clips with Meta's Muse Video 2 (muse-video-2.0) from tools/muse/samples.json. It costs money: 0.08 dollars a second.
Run only by .github/workflows/meta-sample.yml, by hand. The key comes from GG_META_API and is never printed. usage: make.py OUT_DIR MAX_SECONDS [NAME]"""
import base64, json, os, sys, time, urllib.error, urllib.request
OUT, MAX = sys.argv[1], int(sys.argv[2]); ONLY = sys.argv[3] if len(sys.argv) > 3 else ""; HERE = os.path.dirname(os.path.abspath(__file__)); B = "https://api.meta.ai/v1"; KEY = os.environ.get("GG_META_API", "").strip()
if not KEY: sys.exit("STOP: the secret GG_META_API is empty or missing")
jobs = [j for j in json.load(open(HERE + "/samples.json")) if ONLY in ("", j["name"])]; total = sum(j["duration"] for j in jobs)
if not jobs or total > MAX: sys.exit(f"STOP: {total} seconds asked, at most {MAX} allowed")


def call(path, body=None, raw=False):
    r = urllib.request.Request(B + path, json.dumps(body).encode() if body else None, {"Authorization": "Bearer " + KEY, "Content-Type": "application/json", "User-Agent": "video-tool/1.0"})
    try:
        with urllib.request.urlopen(r, timeout=300) as a: d = a.read()
    except urllib.error.HTTPError as e:
        try: x = json.loads(e.read()).get("error", {}); why = f"{x.get('code')}: {x.get('message')}"
        except Exception: why = "no reason given"
        raise RuntimeError(f"{e.code} {why}".replace(KEY, "***")[:400]) from None
    return d if raw else json.loads(d)


os.makedirs(OUT, exist_ok=True); run = {}; bad = 0
for j in jobs:
    pics = [{"image_url": "data:image/jpeg;base64," + base64.b64encode(open(f"{HERE}/{p}.jpg", "rb").read()).decode()} for p in j.get("pictures", [])]
    try: v = call("/videos", {"model": "muse-video-2.0", "prompt": j["prompt"], "duration": j["duration"], "ratio": "9:16", **({"reference_images": pics} if pics else {})}); run[j["name"]] = v["id"]; print(j["name"], "started")
    except Exception as e: bad += 1; print(j["name"], "NOT STARTED", e)
end = time.time() + 1200
while run and time.time() < end:
    time.sleep(15)
    for n, i in list(run.items()):
        try: v = call("/videos/" + i)
        except Exception as e: print(n, "asking again:", e); continue
        if v["status"] == "completed": open(f"{OUT}/{n}.mp4", "wb").write(call(f"/videos/{i}/content", raw=True)); print(n, "done", v.get("seconds"), "seconds"); del run[n]
        elif v["status"] not in ("queued", "in_progress"): bad += 1; print(n, "FAILED", str(v.get("error"))[:400]); del run[n]
sys.exit(1 if bad or run else 0)
