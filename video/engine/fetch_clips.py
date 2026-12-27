"""Get the free stock clips a script needs (Pixabay or Pexels: both free to use and edit).
usage: fetch_clips.py script.json clips_dir resolved_script.json [used_clips.txt]

- A scene with "clip": ID uses that hand-picked Pexels clip (a number), or Pixabay clip ("pb" + number).
- A scene with "clip_query": "words" (and no clip) gets a matching clip from the Pixabay video API
  when PIXABAY_API_KEY is set, else from the Pexels API when PEXELS_API_KEY is set.
  Clips used recently (used_clips.txt) and in this video are skipped.
- With no key or no result, the scene keeps no clip and shows the animated graphics instead.
Clips are kept only for the render and never committed. The resolved script lists every clip
with its page, maker and source, for the credits. Keys are never printed."""
import json, os, subprocess, sys, urllib.parse, urllib.request
src, out, dst = sys.argv[1:4]; used_path = sys.argv[4] if len(sys.argv) > 4 else ""
s = json.load(open(src)); os.makedirs(out, exist_ok=True)
KEY = os.environ.get("PEXELS_API_KEY", "")
PB_KEY = os.environ.get("PIXABAY_API_KEY", "")
PB_CACHE = {}
used = set(open(used_path).read().split()) if used_path and os.path.exists(used_path) else set()
def cid_of(x): return str(x)
clips = {cid_of(c["id"]): c for c in s.get("clips", [])}

def download(cid, url):
    p = os.path.join(out, f"{cid}.mp4")
    if os.path.exists(p) and os.path.getsize(p) > 100000: return True
    r = subprocess.run(["curl", "-sfL", "--retry", "3", "-A", "Mozilla/5.0", "-o", p, url])
    ok = r.returncode == 0 and subprocess.run(["ffprobe", "-v", "error", p]).returncode == 0
    if ok: print("clip", cid, os.path.getsize(p) // 1024, "KB")
    return ok

def search(q):
    url = "https://api.pexels.com/videos/search?" + urllib.parse.urlencode({"query": q, "orientation": "portrait", "per_page": 15})
    req = urllib.request.Request(url, headers={"Authorization": KEY, "User-Agent": "gazab-gyaani-video"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r).get("videos", [])

def search_pixabay(q):
    # one query per scene; results kept for this run (Pixabay asks that requests be cached)
    if q in PB_CACHE: return PB_CACHE[q]
    url = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode({"key": PB_KEY, "q": q[:100], "video_type": "film", "safesearch": "true", "per_page": 20})
    req = urllib.request.Request(url, headers={"User-Agent": "gazab-gyaani-video"})
    with urllib.request.urlopen(req, timeout=30) as r:
        hits = json.load(r).get("hits", [])
    hits.sort(key=lambda h: 0 if (h.get("videos", {}).get("medium", {}).get("height") or 0) >= (h.get("videos", {}).get("medium", {}).get("width") or 1) else 1)
    PB_CACHE[q] = hits
    return hits

def pixabay_file(h):
    v = h.get("videos", {})
    md, lg = v.get("medium", {}), v.get("large", {})
    portrait = (md.get("height") or 0) >= (md.get("width") or 1)
    # a landscape clip is cropped to portrait, so take the large file when there is one for a sharp crop
    for f in ([md, lg] if portrait else [lg, md]):
        if f.get("url") and (f.get("size") or 0) < 120_000_000: return f["url"]
    return None

def best_file(v):
    fs = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and (f.get("height") or 0) >= (f.get("width") or 1)]
    fs.sort(key=lambda f: abs((f.get("height") or 0) - 1920))
    return fs[0]["link"] if fs else None

taken = set(clips)
for ln in s["lines"]:
    sc = ln.get("scene", {})
    q = sc.get("clip_query")
    if sc.get("clip") is None and q and PB_KEY:
        try:
            for h in search_pixabay(q):
                vid = "pb" + str(h["id"])
                if vid in taken or vid in used or (h.get("duration") or 0) < 4: continue
                link = pixabay_file(h)
                if link and download(vid, link):
                    sc["clip"] = vid; taken.add(vid)
                    clips[vid] = {"id": vid, "source": "pixabay", "url": h.get("pageURL", ""), "by": h.get("user", "")}
                    break
        except Exception as e:
            print("Pixabay search failed for", repr(q), type(e).__name__)
    if sc.get("clip") is None and q and KEY:
        try:
            for v in search(q):
                vid = str(int(v["id"]))
                if vid in taken or vid in used or (v.get("duration") or 0) < 4: continue
                link = best_file(v)
                if link and download(vid, link):
                    sc["clip"] = int(vid); taken.add(vid)
                    clips[vid] = {"id": int(vid), "source": "pexels", "url": v.get("url", ""), "by": v.get("user", {}).get("name", "")}
                    break
        except Exception as e:
            print("Pexels search failed for", repr(q), type(e).__name__)
    c = sc.get("clip")
    if c is not None and cid_of(c) in clips and not os.path.exists(os.path.join(out, f"{c}.mp4")):
        ok = False
        if str(c).isdigit():
            ok = download(c, f"https://www.pexels.com/download/video/{int(c)}/")
        if not ok:
            print("clip", c, "could not be downloaded; using graphics"); sc.pop("clip")
s["clips"] = [c for cid, c in clips.items() if any(cid_of(l.get("scene", {}).get("clip")) == cid for l in s["lines"] if l.get("scene", {}).get("clip") is not None)]
# the on-screen credit names where this video's clips really came from
if s.get("credit_line", "").startswith("Videos:"):
    srcs = sorted({c.get("source", "pexels").capitalize() for c in s["clips"]})
    s["credit_line"] = ("Videos: " + " & ".join(srcs) + " (free license)") if srcs else ""
json.dump(s, open(dst, "w"), ensure_ascii=False, indent=1)
print("clips in video:", len(s["clips"]))
