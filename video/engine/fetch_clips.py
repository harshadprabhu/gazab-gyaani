"""Get the free stock clips a script needs (Pexels: free to use and edit).
usage: fetch_clips.py script.json clips_dir resolved_script.json [used_clips.txt]

- A scene with "clip": ID uses that hand-picked Pexels clip.
- A scene with "clip_query": "words" (and no clip) gets a matching portrait clip from the Pexels API,
  when PEXELS_API_KEY is set. Clips used recently (used_clips.txt) and in this video are skipped.
- With no key or no result, the scene keeps no clip and shows the animated graphics instead.
Clips are kept only for the render and never committed. The resolved script lists every clip
with its Pexels page and maker, for the credits."""
import json, os, subprocess, sys, urllib.parse, urllib.request
src, out, dst = sys.argv[1:4]; used_path = sys.argv[4] if len(sys.argv) > 4 else ""
s = json.load(open(src)); os.makedirs(out, exist_ok=True)
KEY = os.environ.get("PEXELS_API_KEY", "")
used = set(open(used_path).read().split()) if used_path and os.path.exists(used_path) else set()
clips = {int(c["id"]): c for c in s.get("clips", [])}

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

def best_file(v):
    fs = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and (f.get("height") or 0) >= (f.get("width") or 1)]
    fs.sort(key=lambda f: abs((f.get("height") or 0) - 1920))
    return fs[0]["link"] if fs else None

taken = set(clips)
for ln in s["lines"]:
    sc = ln.get("scene", {})
    if sc.get("clip") is None and sc.get("clip_query") and KEY:
        try:
            for v in search(sc["clip_query"]):
                vid = int(v["id"])
                if vid in taken or str(vid) in used or (v.get("duration") or 0) < 4: continue
                link = best_file(v)
                if link and download(vid, link):
                    sc["clip"] = vid; taken.add(vid)
                    clips[vid] = {"id": vid, "source": "pexels", "url": v.get("url", ""), "by": v.get("user", {}).get("name", "")}
                    break
        except Exception as e:
            print("clip search failed for", repr(sc["clip_query"]), type(e).__name__)
    if sc.get("clip") is not None and int(sc["clip"]) in clips and not os.path.exists(os.path.join(out, f"{int(sc['clip'])}.mp4")):
        if not download(int(sc["clip"]), f"https://www.pexels.com/download/video/{int(sc['clip'])}/"):
            print("clip", sc["clip"], "could not be downloaded; using graphics"); sc.pop("clip")
s["clips"] = [c for cid, c in clips.items() if any(l.get("scene", {}).get("clip") == cid for l in s["lines"])]
json.dump(s, open(dst, "w"), ensure_ascii=False, indent=1)
print("clips in video:", len(s["clips"]))
