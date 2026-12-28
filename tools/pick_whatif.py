"""Choose the next 3D "what if" video for the Daily video job.
  pick_whatif.py next   prints the first folder in video/whatif/ whose script.json says "approved": true
  pick_whatif.py due    exit code 1 when a video was uploaded in the last 3 hours, or 5 in the last 24
"""
import datetime, glob, json, os, sys


def next_folder(root="video/whatif"):
    for d in sorted(glob.glob(root + "/*/")):
        p = d + "script.json"
        if os.path.exists(p) and os.path.exists(d + "scene.js") and json.load(open(p)).get("approved") is True:
            return d.rstrip("/")
    return ""


def due(root="video", now=None, gap=3, a_day=5):
    now = now or datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    ages = []
    for f in glob.glob(root + "/done*/*/uploaded.json"):
        t = json.load(open(f)).get("uploaded_at_utc")
        if t:
            ages.append((now - datetime.datetime.fromisoformat(t).replace(tzinfo=None)).total_seconds() / 3600)
    return not any(a < gap for a in ages) and sum(a < 24 for a in ages) < a_day


if __name__ == "__main__":
    if sys.argv[1] == "next":
        print(next_folder())
    else:
        sys.exit(0 if due() else 1)
