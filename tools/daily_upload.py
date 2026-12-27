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


def token():
    data = urllib.parse.urlencode({
        "client_id": os.environ["GG_YT_CLIENT_ID"], "client_secret": os.environ["GG_YT_CLIENT_SECRET"],
        "refresh_token": os.environ["GG_YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=30) as r:
        return json.load(r)["access_token"]


def main():
    out, q = sys.argv[1], sys.argv[2]
    s = json.load(open(os.path.join(q, "script.json"))); p = s["post"]
    desc = p["description"] + "\n\nSources:\n" + "\n".join(f"- {x['name']}: {x['url']}" for x in s["sources"])
    if s.get("images"):
        desc += "\n\nImage credits:\n" + "\n".join(f"- {x['credit']} ({x['license']})" for x in s["images"])
    desc += "\n\n" + " ".join(p.get("hashtags", []))
    meta = {"snippet": {"title": p["title"][:100], "description": desc[:4900],
                        "tags": [t.lstrip("#") for t in p.get("hashtags", [])], "categoryId": "27",
                        "defaultLanguage": "hi", "defaultAudioLanguage": "hi"},
            "status": {"privacyStatus": PRIVACY, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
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
    cover = os.path.join(out, "cover.jpg")
    if os.path.exists(cover):  # custom thumbnails can fail on some channels; not fatal
        try:
            t = urllib.request.Request(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid['id']}",
                                       data=open(cover, "rb").read(), method="POST",
                                       headers={"Authorization": f"Bearer {at}", "Content-Type": "image/jpeg"})
            urllib.request.urlopen(t, timeout=60).read(); res["thumbnail"] = "set"
        except Exception as e:
            res["thumbnail"] = "not set (" + type(e).__name__ + ")"
    json.dump(res, open(os.path.join(out, "upload.json"), "w"))
    print(f"Uploaded as {res['privacy']}: video id {res['video_id']}, thumbnail {res.get('thumbnail')}")


if __name__ == "__main__":
    main()
