"""The stock of finished "what if" videos, kept as files of a draft release (seen only by people who can edit the repository).
  stock.py open                make the draft release if it isn't there, and test it with a tiny file
  stock.py missing [N]         JSON list of up to N folders in video/whatif/ whose video is not in stock (or whose script changed)
  stock.py put FOLDER FILE     check a video and keep it
  stock.py get FOLDER OUT_DIR  fetch it, with its post text and cover; exit code 1 when it is not in stock
  stock.py clean               drop videos that were already uploaded
Needs the gh command and GH_TOKEN.
"""
import glob, hashlib, json, os, subprocess, sys, tempfile, time
STYLE = 4  # add 1 after changing the voices or the animation code, so that every waiting video is made again
TAG = "video-stock"; REPO = os.environ.get("GITHUB_REPOSITORY", "harshadprabhu/gazab-gyaani")


def asset(folder, style=None):
    """File name in stock: it changes when what is seen or heard changes, so an old version is never posted."""
    s = json.load(open(folder + "/script.json")); h = hashlib.sha256(json.dumps([style or STYLE, s["lines"], s.get("voice"), s.get("music")], sort_keys=True, ensure_ascii=False).encode())
    if os.path.exists(folder + "/scene.js"): h.update(open(folder + "/scene.js", "rb").read())
    return f"{os.path.basename(folder.rstrip('/'))}.{h.hexdigest()[:8]}.mp4"


def run(*a, **k):
    r = subprocess.run(a, capture_output=True, text=True, **k)
    if r.returncode: sys.exit(f"STOP: {' '.join(a[:5])}: {r.stderr.strip()[-400:]} {r.stdout.strip()[-300:]}")
    return r.stdout


def release():
    r = [x for x in json.loads(run("gh", "api", f"repos/{REPO}/releases?per_page=100")) if x["tag_name"] == TAG]
    return r[0] if r else None


def assets():
    r = release(); out = {}; page = 1
    while r:
        a = json.loads(run("gh", "api", f"repos/{REPO}/releases/{r['id']}/assets?per_page=100&page={page}")); page += 1
        out.update({x["name"]: x["id"] for x in a if x["state"] == "uploaded"})
        if len(a) < 100: break
    return out


def upload(name, path):
    return json.loads(run("gh", "api", "-X", "POST", f"https://uploads.github.com/repos/{REPO}/releases/{release()['id']}/assets?name={name}", "-H", "Content-Type: video/mp4", "--input", path))["id"]


def drop(i, wait=5):
    """Delete one file. GitHub sometimes answers with nothing although the file is gone, so look before trying again."""
    for n in range(3):
        r = subprocess.run(["gh", "api", "-X", "DELETE", f"repos/{REPO}/releases/assets/{i}"], capture_output=True, text=True)
        if not r.returncode or i not in assets().values(): return
        time.sleep(wait * (n + 1))
    sys.exit(f"STOP: file {i} could not be deleted: {r.stderr.strip()[-400:]}")


def used(root="video"):
    """Names of videos that were uploaded already, here or on main: a work branch often still has the script of a video that main has posted (W42, 31 December 2026)."""
    n = {os.path.basename(x) for x in glob.glob(root + "/done*/*")}
    for d in ("done", "done_long"):
        r = subprocess.run(["gh", "api", f"repos/{REPO}/contents/video/{d}?ref=main", "--jq", ".[].name"], capture_output=True, text=True)
        if not r.returncode: n |= set(r.stdout.split())
    return n


def busy():
    """True while the quick way (fast-video.yml) works on a video: one video at a time (owner, 30 and 31 December 2026). The next timed run goes on."""
    r = json.loads(run("gh", "api", f"repos/{REPO}/actions/workflows/fast-video.yml/runs?per_page=10"))["workflow_runs"]
    return any(x["status"] != "completed" for x in r)


def missing(have, root="video/whatif", used=()):
    d = sorted((not json.load(open(p)).get("first"), os.path.dirname(p)) for p in glob.glob(root + "/*/script.json") if not json.load(open(p)).get("hold"))  # those to be posted first are made first; "hold" = the viewers said no, so no machine time
    return [os.path.basename(x) for _, x in d if asset(x) not in have and os.path.basename(x) not in used]


def main(cmd, *a):
    if cmd == "open":
        if not release(): run("gh", "api", f"repos/{REPO}/releases", "-f", f"tag_name={TAG}", "-f", "name=Videos in stock (not posted)", "-f", "body=Finished videos waiting for their turn. Only people who can edit this repository see this page.", "-F", "draft=true")
        with tempfile.TemporaryDirectory() as t:  # find out now, not after an hour of work, whether keeping and fetching a file works
            open(t + "/a", "wb").write(b"test\x00\xff"); i = upload(f"test-{os.getpid()}.mp4", t + "/a")
            got = subprocess.run(["gh", "api", "-H", "Accept: application/octet-stream", f"repos/{REPO}/releases/assets/{i}"], capture_output=True).stdout; drop(i)
            if got != b"test\x00\xff": sys.exit(f"STOP: the test file came back wrong ({len(got)} bytes)")
        print("The stock works")
    elif cmd == "missing":
        if os.environ.get("ONE_AT_A_TIME"):
            time.sleep(15)  # a push can start both ways at once
            if busy(): print("The quick way is at work on a video: nothing else is made now", file=sys.stderr); return print("[]")
        print(json.dumps(missing(assets(), used=used())[:int(a[0]) if a else 20]))
    elif cmd == "put":
        d, f = a; i = json.loads(run("ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", f)); sec = float(i["format"]["duration"])
        if not 20 <= sec <= 175 or {s["codec_type"] for s in i["streams"]} != {"video", "audio"}: sys.exit(f"STOP: bad video ({sec:.0f} s)")
        n = asset(d); base = n.rsplit(".", 2)[0]; tmp = os.path.join(os.path.dirname(os.path.abspath(f)), n); os.replace(f, tmp)
        if n in (old := assets()): drop(old[n])  # made again on purpose
        upload(n, tmp)
        for k, v in assets().items():
            if k != n and k.rsplit(".", 2)[0] == base: drop(v)
        print("In stock:", n)
    elif cmd == "get":
        d, out = a; have = assets(); n = next((x for x in (asset(d), asset(d, 2)) if x in have), None); i = have.get(n)  # until the new look is made, the last one is posted rather than nothing
        if not i: sys.exit(1)
        os.makedirs(out, exist_ok=True)
        with open(out + "/video.mp4", "wb") as f: subprocess.run(["gh", "api", "-H", "Accept: application/octet-stream", f"repos/{REPO}/releases/assets/{i}"], check=True, stdout=f)
        o = json.load(open(d + "/script.json")).get("outro"); run("bash", "video/engine3d/handles.sh", out + "/video.mp4", env={**os.environ, **({"OUTRO": str(int(o))} if o is not None else {})})  # video.mp4 is for YouTube; instagram.mp4 and facebook.mp4 stand beside it, each with its own name only
        open(out + "/script.resolved.json", "w").write(open(d + "/script.json").read()); open(out + "/post.txt", "w").write(run(sys.executable, "video/engine/post_text.py", d + "/script.json"))
        run("ffmpeg", "-y", "-loglevel", "error", "-ss", "1", "-i", out + "/video.mp4", "-frames:v", "1", "-q:v", "2", out + "/cover.jpg"); print("From stock:", n)
    elif cmd == "clean":
        for k, v in assets().items():
            if glob.glob(f"video/done*/{glob.escape(k.rsplit('.', 2)[0])}/"): drop(v); print("Used:", k)


if __name__ == "__main__":
    main(*sys.argv[1:])
