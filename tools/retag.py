"""Put the viral hashtags (viral_tags.json) on videos that are already public: YouTube title, description and tags; Facebook description.
Only hashtags change, never the words. Instagram's API cannot change a caption. No numbers are printed: the log is public.
usage: python3 -I tools/retag.py dry | go     "go" only after the owner's yes."""
import glob, json, os, re, sys, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import igpost
TAGS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "viral_tags.json")))


def new_title(old, tags):
    t = " ".join(w for w in old.split() if not re.fullmatch(r"#\w+", w))
    for h in tags:
        if len((t + " " + h).encode("utf-16-le")) // 2 <= 100: t += " " + h
    return t


def new_text(old, tags):
    """The last lines that hold nothing but hashtags are replaced; everything else stays as it is."""
    L = old.rstrip().split("\n")
    while L and (not L[-1].strip() or all(re.fullmatch(r"#\w+", w) for w in L[-1].split())): L.pop()
    return "\n".join(L).rstrip() + "\n\n" + " ".join(tags)


def funny():
    """Ids of our comedy videos on YouTube and Facebook; all others are fact videos and get no #funny or #comedy, which would not be true."""
    r = set()
    for f in glob.glob("video/done/*/published.json"):
        s = json.load(open(os.path.join(os.path.dirname(f), "script.json")))
        if s.get("kind") == "whatif": r |= set(re.findall(r"[\w-]{11,}", " ".join(str((json.load(open(f)).get(k) or {}).get("url", "")).rstrip("/").split("/")[-1] for k in ("youtube", "facebook"))))
    return r


def req(url, data=None, headers=None, method=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers or {}, method=method), timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {"failed": f"HTTP {e.code} " + igpost.scrub_all(e.read().decode()[:250])}


def youtube(go, fun):
    from publish_all import yt_token
    H = {"Authorization": "Bearer " + yt_token(), "Content-Type": "application/json"}; A = "https://www.googleapis.com/youtube/v3/"
    up = req(A + "channels?part=contentDetails&mine=true", headers=H)["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in req(A + f"playlistItems?part=contentDetails&maxResults=50&playlistId={up}", headers=H)["items"]]
    for v in req(A + "videos?part=snippet,status&id=" + ",".join(ids), headers=H)["items"]:
        if v["status"]["privacyStatus"] != "public": continue
        s = v["snippet"]; T = TAGS["youtube" if v["id"] in fun else "youtube_facts"]
        n = {k: s[k] for k in ("categoryId", "defaultLanguage", "defaultAudioLanguage") if k in s} | {"title": new_title(s["title"], T), "description": new_text(s["description"], T), "tags": [t[1:] for t in T]}
        print("YouTube", v["id"], "|", s["title"], "->", n["title"], flush=True)
        if go:
            r = req(A + "videos?part=snippet", json.dumps({"id": v["id"], "snippet": n}).encode(), H, "PUT"); print("   ", r.get("failed") or ("done" if r["snippet"]["title"] == n["title"] else "title differs"), flush=True)


def facebook(go, fun):
    pid, _, tok = igpost.page_token(); G = f"https://graph.facebook.com/{igpost.VER}/"
    r = req(G + f"{pid}/video_reels?" + urllib.parse.urlencode({"fields": "id,description", "limit": 50, "access_token": tok}))
    if "failed" in r: print("Facebook list", r["failed"]); return
    for v in r["data"]:
        old = v.get("description") or ""; n = new_text(old, TAGS["social" if v["id"] in fun else "social_facts"])
        print("Facebook", v["id"], "|", old[:50].replace("\n", " "), "->", n.split("\n")[-1], flush=True)
        if go:
            x = req(G + v["id"], urllib.parse.urlencode({"description": n, "access_token": tok}).encode(), method="POST"); print("   ", x.get("failed") or ("done" if x.get("success") else "no clear answer"), flush=True)


if __name__ == "__main__":
    go = sys.argv[1] == "go"; fun = funny()
    for f in (youtube, facebook):
        try: f(go, fun)
        except (Exception, SystemExit) as e: print(f.__name__, "stopped:", igpost.scrub_all(f"{type(e).__name__} {e}")[:300])
