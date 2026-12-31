#!/usr/bin/env python3
"""Publish finished Gazab Gyaani videos on all three: YouTube (private -> public), Instagram, Facebook Page.

Runs in GitHub Actions only after Harshad has said yes to this exact set of videos and captions.

usage:
  publish_all.py preview NAME [NAME ...]
      Prints the captions each platform would get. Changes nothing.
  publish_all.py auto
      Only when the repository variable AUTO_PUBLISH is true (Harshad's own switch): publishes every
      finished Short that has a ready copy and isn't on all three yet, and makes finished long
      videos public on YouTube (they are English only, so they have no Instagram/Facebook copy).
  publish_all.py publish NAME [NAME ...] --approved
      For each video: makes the YouTube upload public (adding links to Instagram and Facebook),
      posts it on Instagram, and posts it on the Facebook Page. Refuses without --approved.

  publish_all.py posted
      Lists the finished Shorts whose ready copy can be cleared away.

NAME is a folder in video/done/ or video/done_long/ (it holds script.json and uploaded.json).
The video file itself is read from the ready-videos branch: ready/NAME.instagram.mp4 and
ready/NAME.facebook.mp4, each with only that platform's name on it, or one ready/NAME.mp4 for both (checked out into ready/).
Writes video/done*/NAME/published.json with the links, so a video is never posted twice.
"""
import json, os, sys, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import igpost  # noqa: E402

IG_LINK = "instagram.com/gazab_gyani"
FB_LINK = "facebook.com/1595789770277742"
REPO = os.environ.get("GITHUB_REPOSITORY", "harshadprabhu/gazab-gyaani")


def folder(name):
    for d in ("video/done", "video/done_long"):
        p = os.path.join(d, name)
        if os.path.isdir(p):
            return p
    raise SystemExit(f"No finished video called {name}")


def ready_copy(name, key):
    """The file for this platform: its own copy, or the one copy both share (older videos). None when it isn't there."""
    for n in (f"{name}.{key}.mp4", f"{name}.mp4"):
        if os.path.exists(os.path.join("ready", "ready", n)):
            return n


def credits(s, with_urls):
    lines = []
    if s.get("sources"):
        if with_urls:
            lines.append("Sources:\n" + "\n".join(f"- {x['name']}: {x['url']}" for x in s["sources"]))
        else:
            lines.append("Sources: " + ", ".join(x["name"] for x in s["sources"]))
    if s.get("images"):
        lines.append("Images: " + "; ".join(f"{x['credit']} ({x['license']})" for x in s["images"]))
    if s.get("clips"):
        srcs = " and ".join(sorted({c.get("source", "pexels").capitalize() for c in s["clips"]}))
        lines.append("Video clips: " + srcs)
    return "\n\n".join(lines)


VIRAL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "viral_tags.json")))


def yt_title(s):
    """The title, then as many of the viral hashtags as fit in YouTube's 100 letters: the Shorts that boom carry them in the title."""
    t = " ".join(w for w in s["post"]["title"].split() if not w.startswith("#"))
    if s.get("kind") != "whatif": return s["post"]["title"][:100]
    for h in VIRAL["youtube"]:
        if len((t + " " + h).encode("utf-16-le")) // 2 <= 100: t += " " + h
    return t


def tags(s, keep_shorts, social=False):
    # the owner's rule (29 December 2026): only the viral ones, the same on every post; a script's own hashtags are not used
    return " ".join(VIRAL["social" if social else "youtube"])  # 5 each: Instagram is reported to allow no more


def captions(s):
    # YouTube gets the English upload's text from "post"; Instagram and Facebook get the Hindi
    # copy's text from "post_hi" when the script has one (else "post").
    soc = s.get("post_hi") or s["post"]
    d = soc["description"].strip()
    ytd = s["post"]["description"].strip()
    # Instagram and Facebook: no link and no name of another platform (owner, 1 January 2027: Facebook says captions without links do best).
    # Instagram makes @names tappable, never web links.
    ig = f"{d}\n\nFollow karein: @gazab_gyani\n\n{credits(s, False)}\n\n{tags(s, False, True)}"
    fb = f"{d}\n\nFollow karein: Gazab Gyani\n\n{credits(s, False)}\n\n{tags(s, False, True)}"
    yt = (f"{ytd}\n\n{credits(s, True)}\n\nFollow on Instagram: https://www.{IG_LINK}\nFollow on Facebook: https://www.{FB_LINK}"
          f"\n\n{tags(s, True)}")
    return {"youtube_title": yt_title(s), "youtube_description": yt[:4900],
            "instagram": ig[:2200], "facebook": fb}


def yt_token():
    data = urllib.parse.urlencode({
        "client_id": os.environ["GG_YT_CLIENT_ID"], "client_secret": os.environ["GG_YT_CLIENT_SECRET"],
        "refresh_token": os.environ["GG_YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=30) as r:
        return json.load(r)["access_token"]


def yt_public(video_id, s, cap):
    at = yt_token()
    p = s["post"]
    lang = s.get("lang") or ("en" if s.get("post_hi") else "hi")  # with a separate Hindi copy, the YouTube upload is the English one
    # an update resets any status setting left out: without "embeddable" YouTube blocks link previews and embeds
    body = {"id": video_id,
            "snippet": {"title": cap["youtube_title"], "description": cap["youtube_description"],
                        "tags": [t.lstrip("#") for t in VIRAL["youtube"]], "categoryId": "27",
                        "defaultLanguage": lang, "defaultAudioLanguage": lang},
            "status": {"privacyStatus": "public", "embeddable": True, "publicStatsViewable": True, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": s.get("kind") != "whatif"}}
    rq = urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?part=snippet,status",
                                data=json.dumps(body).encode(), method="PUT",
                                headers={"Authorization": f"Bearer {at}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(rq, timeout=60) as r:
            v = json.load(r)
    except urllib.error.HTTPError as e:
        return {"ok": False, "error": f"HTTP {e.code} {e.read().decode()[:300]}"}
    privacy = v.get("status", {}).get("privacyStatus")
    return {"ok": privacy == "public", "privacy": privacy, "url": f"https://youtu.be/{video_id}"}


PLATFORMS = ("youtube", "instagram", "facebook")


def settled(done, key):
    """Posted, or possibly posted (no clear answer): either way it must not be sent again automatically."""
    v = done.get(key) or {}
    return bool(v.get("ok") or v.get("unsure"))


def wanted(f):
    """Long widescreen videos are English only and have no Hindi copy, so they go to YouTube alone."""
    return ("youtube",) if os.path.basename(os.path.dirname(f)) == "done_long" else PLATFORMS


def finished(done, f):
    return bool(done.get("closed")) or all(settled(done, k) for k in wanted(f))


def save(pj, out):
    tmp = pj + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(out, fh, indent=1)
    os.replace(tmp, pj)


def main(argv):
    flags = [a for a in argv if a.startswith("--")]
    args = [a for a in argv if not a.startswith("--")]
    if args == ["posted"]:  # names whose ready copy is no longer needed: confirmed on every platform, or closed
        for n in sorted(os.listdir("video/done")) if os.path.isdir("video/done") else []:
            pj = os.path.join("video/done", n, "published.json")
            d = json.load(open(pj)) if os.path.exists(pj) else {}
            if d.get("closed") or all((d.get(k) or {}).get("ok") for k in PLATFORMS):
                print(n)
        return
    if args and args[0] == "auto":
        if os.environ.get("AUTO_PUBLISH", "").strip().lower() != "true":
            print("Auto mode is off (repository variable AUTO_PUBLISH is not true). Nothing published.")
            return
        names = []
        for d in ("video/done", "video/done_long"):
            for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
                f = os.path.join(d, n)
                pj = os.path.join(f, "published.json")
                done = json.load(open(pj)) if os.path.exists(pj) else {}
                if finished(done, f):
                    continue
                sj = json.load(open(os.path.join(f, "script.json"), encoding="utf-8"))
                if not done and sj.get("hold"):
                    continue  # uploaded as private, then stopped by the owner
                if not done and sj.get("not_before", "") > (os.environ.get("SLOT") or "9"):
                    continue  # the owner chose a time ("2027-01-01T19:00", India time): not at an earlier slot
                has_copy = ready_copy(n, "instagram") and ready_copy(n, "facebook")
                if os.path.exists(os.path.join(f, "uploaded.json")) and (has_copy or wanted(f) == ("youtube",)):
                    names.append(n)
        # one new video per time slot, oldest upload first; a video that is only missing on some platform is finished at any time
        started = [n for n in names if os.path.exists(os.path.join(folder(n), "published.json"))]
        fresh = sorted((n for n in names if n not in started), key=lambda n: json.load(open(os.path.join(folder(n), "uploaded.json"))).get("uploaded_at_utc", ""))
        names = started + (fresh[:1] if os.environ.get("SLOT") else [])
        if not names:
            print("Auto mode: no new videos waiting.")
            return
        print("Auto mode: publishing " + " ".join(names))
        args, flags = ["publish"] + names, flags + ["--approved"]
    if len(args) < 2 or args[0] not in ("preview", "publish"):
        raise SystemExit(__doc__)
    mode, names = args[0], args[1:]
    if mode == "publish" and "--approved" not in flags:
        raise SystemExit("Refusing to publish without --approved (Harshad's yes to this exact set)")
    results, failed = {}, []
    for name in names:
        f = folder(name)
        s = json.load(open(os.path.join(f, "script.json"), encoding="utf-8"))
        cap = captions(s)
        if mode == "preview":
            results[name] = cap
            continue
        pj = os.path.join(f, "published.json")
        done = json.load(open(pj)) if os.path.exists(pj) else {}
        if finished(done, f):
            results[name] = {"skipped": "nothing left to publish"}
            continue
        up = json.load(open(os.path.join(f, "uploaded.json")))
        out = dict(done)
        if os.environ.get("SLOT") and not done:
            out["slot"] = os.environ["SLOT"]
        tmp = os.path.join(os.environ.get("RUNNER_TEMP", "/tmp"), f"{name}-cap.txt")
        for key in wanted(f):
            if settled(done, key):
                continue
            try:
                if key == "youtube":
                    out[key] = yt_public(up["video_id"], s, cap)
                else:
                    copy = ready_copy(name, key) or f"{name}.mp4"
                    video = os.path.join("ready", "ready", copy)
                    os.environ["GG_VIDEO_URL"] = f"https://raw.githubusercontent.com/{REPO}/ready-videos/ready/{copy}"
                    with open(tmp, "w", encoding="utf-8") as fh:
                        fh.write(cap[key])
                    if key == "instagram":
                        _, link = igpost.ig_publish(igpost.upload(video, tmp))
                        out[key] = {"ok": True, "url": link}
                    else:
                        r = igpost.fb_reel(video, tmp)
                        out[key] = {"ok": True, "url": r.get("url"), "kind": r.get("kind")}
            except igpost.MaybePosted as e:
                out[key] = {"ok": False, "unsure": True, "error": str(e)[:300],
                            "note": "may already be live: check the account, then set ok to true or delete this entry to retry"}
                print(f"::warning::{name}: {key} may or may not have posted. Check the account.")
            except (SystemExit, Exception) as e:  # one platform's trouble must not lose the others' record
                out[key] = {"ok": False, "error": f"{type(e).__name__}: {igpost.scrub_all(str(e))[:300]}"}
            # saved after every platform, so a crash or timeout later can't cause a second post
            if any(settled(out, k) for k in PLATFORMS):
                save(pj, out)
        failed += [f"{name}: {k}" for k in wanted(f) if not settled(out, k)]
        results[name] = out
    print(json.dumps(results, indent=2, ensure_ascii=False))
    if failed:  # a red run, so a dead key or a refused post gets noticed; auto mode tries again next hour
        raise SystemExit("Not published: " + "; ".join(failed))


if __name__ == "__main__":
    main(sys.argv[1:])
