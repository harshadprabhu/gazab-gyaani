"""Upload one made video to the Gazab Gyaani YouTube channel as a PRIVATE Short.

usage: python3 -I tools/daily_upload.py OUT_DIR QUEUE_DIR
  OUT_DIR holds video.mp4 and cover.jpg; QUEUE_DIR holds script.json (title, description, tags).

Privacy is fixed to "private" in this file on purpose. Nothing here makes a video public or
schedules it to go public: that stays Harshad's decision for each video.
Keys come from the GG_YT_* Actions secrets and are never printed. This repo is public, so the
log shows only the video id.
"""
import json, os, sys, urllib.parse, urllib.request

PRIVACY = "private"  # do not change: going public is Harshad's call per video


def cartoon(folder):
    """The 3D "what if" videos are plain cartoons. YouTube asks for its altered-content mark only on content
    that seems realistic (support.google.com/youtube/answer/14328491), so they don't carry it."""
    p = os.path.join(folder, "script.json")
    return os.path.exists(p) and json.load(open(p)).get("kind") == "whatif"


def token():
    data = urllib.parse.urlencode({
        "client_id": os.environ["GG_YT_CLIENT_ID"], "client_secret": os.environ["GG_YT_CLIENT_SECRET"],
        "refresh_token": os.environ["GG_YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=30) as r:
        return json.load(r)["access_token"]


VIRAL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "viral_tags.json")))["youtube"]


def main():
    out, q = sys.argv[1], sys.argv[2]
    rs = os.path.join(out, "script.resolved.json")
    s = json.load(open(rs if os.path.exists(rs) else os.path.join(q, "script.json"))); p = s["post"]
    desc = p["description"] + "\n\nSources:\n" + "\n".join(f"- {x['name']}: {x['url']}" for x in s["sources"])
    if s.get("images"):
        desc += "\n\nImage credits:\n" + "\n".join(f"- {x['credit']} ({x['license']})" for x in s["images"])
    if s.get("clips"):
        makers = sorted({c.get("by") for c in s["clips"] if c.get("by")})
        srcs = " and ".join(sorted({c.get("source", "pexels").capitalize() for c in s["clips"]}))
        desc += "\n\nVideo clips: " + srcs + (" (" + ", ".join(makers) + ")" if makers else "")
    desc += "\n\n" + " ".join(VIRAL)
    meta = {"snippet": {"title": p["title"][:100], "description": desc[:4900],
                        "tags": [t.lstrip("#") for t in VIRAL], "categoryId": "27",
                        "defaultLanguage": s.get("lang", "hi"), "defaultAudioLanguage": s.get("lang", "hi")},
            "status": {"privacyStatus": PRIVACY, "embeddable": True, "publicStatsViewable": True, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": not cartoon(q)}}
    assert meta["status"]["privacyStatus"] == "private" and "publishAt" not in meta["status"]
    at = token(); video = os.path.join(out, "video.mp4"); size = os.path.getsize(video)
    rq = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(meta).encode(), method="POST",
        headers={"Authorization": f"Bearer {at}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    with urllib.request.urlopen(rq, timeout=60) as r:
        loc = r.headers["Location"]
    with open(video, "rb") as f:
        up = urllib.request.Request(loc, data=f.read(), method="PUT",
                                    headers={"Authorization": f"Bearer {at}", "Content-Type": "video/mp4"})
    with urllib.request.urlopen(up, timeout=600) as r:
        vid = json.load(r)
    res = {"video_id": vid["id"], "privacy": vid.get("status", {}).get("privacyStatus", PRIVACY)}
    # No custom thumbnail call: it costs 50 quota units, and 6 uploads a day already use 9,600 of 10,000.
    json.dump(res, open(os.path.join(out, "upload.json"), "w"))
    print(f"Uploaded as {res['privacy']}: video id {res['video_id']}")


if __name__ == "__main__":
    main()
