"""Choose the next 3D "what if" video for the Daily video job.
  pick_whatif.py next   prints the first folder in video/whatif/ whose script.json says "approved": true
  pick_whatif.py due    exit code 1 when a video was already uploaded in the last 16 hours
"""
import datetime, glob, json, os, sys


def next_folder(root="video/whatif"):
    for d in sorted(glob.glob(root + "/*/")):
        p = d + "script.json"
        if os.path.exists(p) and os.path.exists(d + "scene.js") and json.load(open(p)).get("approved") is True:
            return d.rstrip("/")
    return ""


def due(root="video", now=None, hours=16):
    now = now or datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    for f in glob.glob(root + "/done*/*/uploaded.json"):
        t = json.load(open(f)).get("uploaded_at_utc")
        if t and now - datetime.datetime.fromisoformat(t).replace(tzinfo=None) < datetime.timedelta(hours=hours):
            return False
    return True


if __name__ == "__main__":
    if sys.argv[1] == "next":
        print(next_folder())
    else:
        sys.exit(0 if due() else 1)
