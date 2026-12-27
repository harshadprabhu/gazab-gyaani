#!/usr/bin/env python3
"""Gazab Gyaani on Instagram: check the key, or post one Reel.

Runs in GitHub Actions (this workspace can't reach Meta's hosts). This repo is public,
so its logs are public: the script never prints the key, and prints no stats.

usage:
  igpost.py check
      Confirms the key works and shows which Instagram account it reaches.
      If GG_IG_USER_ID is not set yet, it lists the Instagram account id(s) linked to the key.
  igpost.py fbpost VIDEO.mp4 CAPTION_FILE --approved
      Publishes the video as a Reel on the linked Facebook Page.
  igpost.py perms
      Lists which permissions the key has (names only).
  igpost.py post VIDEO.mp4 CAPTION_FILE --approved
      Uploads the video as a Reel and publishes it. Refuses without --approved,
      which is set only after Harshad has said yes to this exact post.
  igpost.py stage VIDEO.mp4 CAPTION_FILE
      Uploads and lets Instagram process the video, but does NOT publish it.
      A dry run: nothing appears on the account.

Secrets (environment): GG_IG_ACCESS_TOKEN, GG_IG_USER_ID
Route (environment, optional): GG_IG_ROUTE=facebook (default: Facebook Page + system user key)
                                or GG_IG_ROUTE=instagram (Instagram login key, no Page)
"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request

VER = os.environ.get("GG_IG_API_VERSION", "v21.0")
ROUTE = os.environ.get("GG_IG_ROUTE", "facebook").strip().lower()
GRAPH = f"https://graph.instagram.com/{VER}" if ROUTE == "instagram" else f"https://graph.facebook.com/{VER}"
RUPLOAD = f"https://rupload.facebook.com/ig-api-upload/{VER}"
TOKEN = os.environ.get("GG_IG_ACCESS_TOKEN", "").strip()
IG_ID = os.environ.get("GG_IG_USER_ID", "").strip()


class MaybePosted(SystemExit):
    """The publish request was sent but no clear answer came back: the post may be live, so never retry it blindly."""


def scrub(text):
    return text.replace(TOKEN, "***") if TOKEN else text


def call(method, path, params=None, raw=None, headers=None, base=None):
    url = (base or GRAPH) + "/" + path.lstrip("/")
    params = dict(params or {})
    h = dict(headers or {})
    body = raw
    if raw is None:
        params["access_token"] = TOKEN
        if method == "GET":
            url += "?" + urllib.parse.urlencode(params)
        else:
            body = urllib.parse.urlencode(params).encode()
    r = urllib.request.Request(url, data=body, method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=600) as resp:
            txt = resp.read().decode() or "{}"
            return json.loads(txt)
    except urllib.error.HTTPError as e:
        msg = scrub(e.read().decode()[:600])
        raise SystemExit(f"{method} {url.split('?')[0]} failed: HTTP {e.code} {msg}")


def ig_publish(cid):
    """Publish a processed Instagram upload. Returns (post id, link or None)."""
    body = urllib.parse.urlencode({"creation_id": cid, "access_token": TOKEN}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{GRAPH}/{IG_ID}/media_publish", data=body, method="POST"), timeout=600) as r:
            pid = json.loads(r.read().decode())["id"]
    except urllib.error.HTTPError as e:
        msg = f"Instagram publish failed: HTTP {e.code} {scrub(e.read().decode()[:600])}"
        raise MaybePosted(msg) if e.code >= 500 else SystemExit(msg)
    except Exception as e:
        raise MaybePosted(f"Instagram publish gave no clear answer: {type(e).__name__}")
    try:  # the post is live from here on: a failed link lookup must not look like a failed post
        return pid, call("GET", pid, {"fields": "permalink"}).get("permalink")
    except (SystemExit, Exception):
        return pid, None


PAGE_SECRET = []


def scrub_all(text):
    text = scrub(text)
    for t in PAGE_SECRET:
        text = text.replace(t, "***")
    return text


def page_token():
    """The Gazab Gyaani Page's own key, read from the system user key. Never printed."""
    pages = call("GET", "me/accounts", {"fields": "id,name,access_token,instagram_business_account"})
    for p in pages.get("data", []):
        if not IG_ID or (p.get("instagram_business_account") or {}).get("id") == IG_ID:
            PAGE_SECRET.append(p["access_token"])
            return p["id"], p["name"], p["access_token"]
    raise SystemExit("No Facebook Page linked to this Instagram account")


def fits_fb_reel(video):
    """Facebook Page Reels take only vertical videos of 3 to 90 seconds."""
    import subprocess
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height:format=duration", "-of", "json", video],
                             capture_output=True, text=True, timeout=60).stdout
        d = json.loads(out)
        w, h = d["streams"][0]["width"], d["streams"][0]["height"]
        dur = float(d["format"]["duration"])
    except Exception:
        return True
    return h > w and 3 <= dur <= 90


def fb_reel(video, caption_file):
    need_token()
    if not os.path.exists(video):
        raise SystemExit(f"no video at {video}")
    caption = open(caption_file, encoding="utf-8").read().strip()
    pid, pname, ptok = page_token()
    base = f"https://graph.facebook.com/{VER}"
    def pcall(method, path, params):
        url = f"{base}/{path}"
        params = dict(params, access_token=ptok)
        body = None
        if method == "GET":
            url += "?" + urllib.parse.urlencode(params)
        else:
            body = urllib.parse.urlencode(params).encode()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=body, method=method), timeout=600) as r:
                return json.loads(r.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            raise SystemExit(f"{method} {url.split('?')[0]} failed: HTTP {e.code} {scrub_all(e.read().decode()[:600])}")
    if not fits_fb_reel(video):  # long or widescreen: a normal Page video
        url = os.environ.get("GG_VIDEO_URL", "").strip()
        if not url:
            raise SystemExit("A long video needs its public address (GG_VIDEO_URL)")
        try:
            v = pcall("POST", f"{pid}/videos", {"file_url": url, "description": caption, "published": "true"})
        except SystemExit as e:
            raise MaybePosted(str(e)) if "failed: HTTP 5" in str(e) else e
        except Exception as e:
            raise MaybePosted(f"Facebook publish gave no clear answer: {type(e).__name__}")
        vid = v["id"]
        s2, vs = {}, None
        for _ in range(30):
            try:
                s2 = pcall("GET", vid, {"fields": "status,permalink_url"})
            except (SystemExit, OSError, ValueError):
                time.sleep(30)
                continue
            vs = (s2.get("status") or {}).get("video_status")
            if vs in ("ready", "published"):
                break
            if vs == "error":
                raise SystemExit(f"Facebook couldn't process the video: {json.dumps(s2.get('status'))[:400]}")
            time.sleep(30)
        link = s2.get("permalink_url") or ""
        if link.startswith("/"):
            link = "https://www.facebook.com" + link
        return {"page": pname, "kind": "video", "video_id": vid, "url": link, "status": vs}
    st = pcall("POST", f"{pid}/video_reels", {"upload_phase": "start"})
    vid = st["video_id"]
    size = os.path.getsize(video)
    r = urllib.request.Request(f"https://rupload.facebook.com/video-upload/{VER}/{vid}", data=open(video, "rb").read(),
                               method="POST", headers={"Authorization": f"OAuth {ptok}", "offset": "0", "file_size": str(size)})
    try:
        with urllib.request.urlopen(r, timeout=600) as resp:
            resp.read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Facebook upload failed: HTTP {e.code} {scrub_all(e.read().decode()[:600])}")
    try:
        pcall("POST", f"{pid}/video_reels", {"upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
                                             "description": caption})
    except SystemExit as e:
        raise MaybePosted(str(e)) if "failed: HTTP 5" in str(e) else e
    except Exception as e:
        raise MaybePosted(f"Facebook publish gave no clear answer: {type(e).__name__}")
    s2, status = {}, {}
    for _ in range(20):
        try:
            s2 = pcall("GET", vid, {"fields": "status,permalink_url"})
        except (SystemExit, OSError, ValueError):  # just after publishing, Facebook can briefly say the video doesn't exist
            time.sleep(30)
            continue
        status = (s2.get("status") or {})
        vs = status.get("video_status")
        if vs in ("ready", "published") or (status.get("publishing_phase") or {}).get("status") == "complete":
            break
        if vs == "error":
            raise SystemExit(f"Facebook couldn't process the video: {json.dumps(status)[:400]}")
        time.sleep(30)
    link = s2.get("permalink_url") or f"/reel/{vid}/"
    if link.startswith("/"):
        link = "https://www.facebook.com" + link
    return {"page": pname, "page_url": f"https://www.facebook.com/{pid}", "video_id": vid, "url": link,
            "kind": "reel", "status": status.get("video_status")}


def need_token():
    if not TOKEN:
        raise SystemExit("GG_IG_ACCESS_TOKEN is not set (add it as a repository secret)")


def check():
    need_token()
    if not IG_ID:
        if ROUTE == "instagram":
            me = call("GET", "me", {"fields": "user_id,username,account_type"})
            print(json.dumps({"route": ROUTE, "ig_user_id": me.get("user_id"), "username": me.get("username"),
                              "account_type": me.get("account_type")}, indent=2))
        else:
            pages = call("GET", "me/accounts", {"fields": "name,instagram_business_account{id,username}"})
            out = [{"page": p.get("name"), "ig_user_id": (p.get("instagram_business_account") or {}).get("id"),
                    "username": (p.get("instagram_business_account") or {}).get("username")}
                   for p in pages.get("data", [])]
            print(json.dumps({"route": ROUTE, "linked_accounts": out}, indent=2))
        print("GG_IG_USER_ID is not set yet: save the ig_user_id above as that secret.")
        return
    info = call("GET", IG_ID, {"fields": "username,media_count"})
    lim = call("GET", f"{IG_ID}/content_publishing_limit", {"fields": "quota_usage,config"})
    print(json.dumps({"route": ROUTE, "username": info.get("username"), "posts": info.get("media_count"),
                      "posts_used_last_24h": (lim.get("data") or [{}])[0].get("quota_usage")}, indent=2))
    print("Key works.")


def upload(video, caption_file):
    need_token()
    if not IG_ID:
        raise SystemExit("GG_IG_USER_ID is not set")
    if not os.path.exists(video):
        raise SystemExit(f"no video at {video}")
    caption = open(caption_file, encoding="utf-8").read().strip()[:2200]
    public_url = os.environ.get("GG_VIDEO_URL", "").strip()
    if public_url:  # Instagram fetches the file itself from this public address
        c = call("POST", f"{IG_ID}/media", {"media_type": "REELS", "video_url": public_url,
                                              "caption": caption, "share_to_feed": "true"})
        cid = c["id"]
    else:
        c = call("POST", f"{IG_ID}/media", {"media_type": "REELS", "upload_type": "resumable",
                                              "caption": caption, "share_to_feed": "true"})
        cid = c["id"]
        size = os.path.getsize(video)
        call("POST", cid, raw=open(video, "rb").read(), base=RUPLOAD,
             headers={"Authorization": f"OAuth {TOKEN}", "offset": "0", "file_size": str(size)})
    for _ in range(20):  # Meta suggests about one check a minute
        st = call("GET", cid, {"fields": "status_code,status"})
        if st.get("status_code") == "FINISHED":
            return cid
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise SystemExit(f"Instagram couldn't process the video: {st}")
        time.sleep(30)
    raise SystemExit("Instagram is still processing after 10 minutes; nothing was published")


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    flags = [a for a in argv if a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    if args[0] == "check":
        return check()
    if args[0] == "fbpost" and len(args) == 3:
        if "--approved" not in flags:
            raise SystemExit("Refusing to publish without --approved (Harshad's yes to this exact post)")
        print(json.dumps(fb_reel(args[1], args[2]), indent=2))
        return
    if args[0] == "fbrecent":
        need_token()
        pid, pname, ptok = page_token()
        url = f"https://graph.facebook.com/{VER}/{pid}/video_reels?" + urllib.parse.urlencode(
            {"fields": "id,description,created_time,permalink_url", "limit": "10", "access_token": ptok})
        with urllib.request.urlopen(url, timeout=60) as r:
            d = json.loads(r.read().decode())
        print(json.dumps([{"id": x.get("id"), "created": x.get("created_time"),
                           "starts": (x.get("description") or "")[:40], "url": x.get("permalink_url")}
                          for x in d.get("data", [])], indent=2, ensure_ascii=False))
        return
    if args[0] == "perms":
        need_token()
        d = call("GET", "me/permissions")
        print(json.dumps({"granted": sorted(x["permission"] for x in d.get("data", []) if x.get("status") == "granted"),
                          "not_granted": sorted(x["permission"] for x in d.get("data", []) if x.get("status") != "granted")}, indent=2))
        return
    if args[0] in ("stage", "post") and len(args) == 3:
        if args[0] == "post" and "--approved" not in flags:
            raise SystemExit("Refusing to publish without --approved (Harshad's yes to this exact post)")
        cid = upload(args[1], args[2])
        if args[0] == "stage":
            print(json.dumps({"staged": True, "published": False}, indent=2))
            print("Video processed fine. Nothing was published.")
            return
        pid, link = ig_publish(cid)
        print(json.dumps({"published": True, "id": pid, "url": link}, indent=2))
        return
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
