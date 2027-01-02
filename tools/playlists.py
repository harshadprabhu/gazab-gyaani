"""Group our public YouTube videos into playlists, so one finished video leads into the next (more watch time).

  playlists.py plan          print the planned playlists and which of our videos go in them (no login needed)
  playlists.py run           create any missing playlist and add the public videos to it, in order (needs the YouTube login)

A video is added only when it is already PUBLIC, so a private one never shows as "[Private video]" in a public playlist.
Safe to run again: a playlist that exists is reused, and a video already in it is left alone.
Needs GG_YT_CLIENT_ID, GG_YT_CLIENT_SECRET and GG_YT_REFRESH_TOKEN (the same login the Publish job uses).
"""
import json, os, sys, glob, urllib.parse, urllib.request, urllib.error

# Each playlist: its title (shown on YouTube), one line of description, and our folders in the order we want them.
# A video may sit in more than one list. A folder with no public video yet is simply skipped until it goes public.
PLAYLISTS = [
    ("Dada ke Kisse", "Dada ji har baar kehte hain 'main wahaan tha!' - aur har sachchai ke peeche ek asli science ya itihaas.",
     ["W38-dada-and-the-ice-ship", "W39-dada-and-the-ghost-bell", "W40-dada-the-flying-postman"]),
    ("Agar... Toh?! - Gazab What-If", "Ek paagal sawaal, ek asli science ka jawaab, aur poore parivaar ki hansi.",
     ["W01-baraat-to-moon", "W06-dabbawala-to-mars", "W02-auto-around-earth", "W42-baraat-to-the-sun", "W40-dada-the-flying-postman"]),
    ("Gazab Facts - Anokhe Sach", "Chhote-chhote anokhe sach: jaanwar, space, sharir aur khaana.",
     ["001-flamingo-pink-from-food", "002-hummingbird-flies-backwards", "003-wombat-cube-poop",
      "W13-oldest-light", "W11-baboon-hard-work", "W26-aliens-in-the-microwave",
      "W34-dadi-pickle-on-mars", "W37-bas-ghar-ke-log"]),
]
API = "https://www.googleapis.com/youtube/v3"


def video_id(folder):
    """The YouTube id of an uploaded video, from its done folder; None if it was never uploaded."""
    for u in glob.glob(f"video/done*/{folder}/uploaded.json"):
        d = json.load(open(u)); return d.get("video_id") or d.get("id")
    return None


def token():
    data = urllib.parse.urlencode({
        "client_id": os.environ["GG_YT_CLIENT_ID"], "client_secret": os.environ["GG_YT_CLIENT_SECRET"],
        "refresh_token": os.environ["GG_YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    with urllib.request.urlopen("https://oauth2.googleapis.com/token", data, timeout=30) as r:
        return json.load(r)["access_token"]


def call(method, path, at, params=None, body=None):
    url = f"{API}/{path}?" + urllib.parse.urlencode(params or {})
    req = urllib.request.Request(url, method=method, headers={"Authorization": "Bearer " + at,
        **({"Content-Type": "application/json"} if body is not None else {})},
        data=json.dumps(body).encode() if body is not None else None)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r) if r.length != 0 and method != "DELETE" else {}


def public_ids(at, ids):
    """Of the given video ids, the ones that are public right now."""
    ok = set()
    for i in range(0, len(ids), 50):
        chunk = [x for x in ids[i:i + 50] if x]
        if not chunk: continue
        r = call("GET", "videos", at, {"part": "status", "id": ",".join(chunk)})
        ok |= {v["id"] for v in r.get("items", []) if v["status"]["privacyStatus"] == "public"}
    return ok


def my_playlists(at):
    out, page = {}, None
    while True:
        r = call("GET", "playlists", at, {"part": "snippet", "mine": "true", "maxResults": 50, **({"pageToken": page} if page else {})})
        out.update({v["snippet"]["title"]: v["id"] for v in r.get("items", [])})
        page = r.get("nextPageToken")
        if not page: break
    return out


def items_in(at, pid):
    out, page = set(), None
    while True:
        try:
            r = call("GET", "playlistItems", at, {"part": "contentDetails", "playlistId": pid, "maxResults": 50, **({"pageToken": page} if page else {})})
        except urllib.error.HTTPError as e:
            if e.code == 404: return out  # a brand-new or empty playlist has no items yet
            raise
        out |= {v["contentDetails"]["videoId"] for v in r.get("items", [])}
        page = r.get("nextPageToken")
        if not page: break
    return out


def main(cmd):
    plan = [(title, desc, [(f, video_id(f)) for f in folders]) for title, desc, folders in PLAYLISTS]
    if cmd == "plan":
        for title, desc, vids in plan:
            print(f"\n## {title}\n   {desc}")
            for f, v in vids: print(f"   {'-' if v else 'x'} {f}  {v or '(not uploaded yet)'}")
        return
    at = token(); have = my_playlists(at)
    for title, desc, vids in plan:
        pid = have.get(title); fresh = not pid
        if fresh:
            pid = call("POST", "playlists", at, {"part": "snippet,status"},
                       {"snippet": {"title": title, "description": desc}, "status": {"privacyStatus": "public"}})["id"]
            print("made playlist:", title, pid)
        else:
            print("playlist exists:", title, pid)
        want = [v for _, v in vids if v]
        pub = public_ids(at, want); inside = set() if fresh else items_in(at, pid)
        for v in want:
            if v not in pub: print("   skip (not public yet):", v); continue
            if v in inside: print("   already in:", v); continue
            call("POST", "playlistItems", at, {"part": "snippet"},
                 {"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": v}}})
            print("   added:", v)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "plan")
