"""Choose the next "what if" or true-story video for the Daily video job.
  pick_whatif.py next   prints a folder in video/whatif/ whose script.json says "approved": true; the two styles take turns
  pick_whatif.py due    exit code 1 when 5 were uploaded in the last 24 hours, or 3 already wait to go public
"""
import datetime, glob, json, os, sys


def style(s):
    return s.get("style", "whatif")


def last_style(root):
    best = ("", "")
    for f in glob.glob(root + "/done/*/uploaded.json"):
        p = os.path.dirname(f) + "/script.json"
        if os.path.exists(p):
            best = max(best, (json.load(open(f)).get("uploaded_at_utc", ""), style(json.load(open(p)))))
    return best[1]


def next_folder(root="video/whatif"):
    ok = [(d.rstrip("/"), json.load(open(d + "script.json"))) for d in sorted(glob.glob(root + "/*/")) if os.path.exists(d + "script.json")]
    today = datetime.date.today().isoformat()
    ok = [(d, style(s)) for d, s in ok if s.get("approved") is True and s.get("expires", "9") >= today]; last = last_style(os.path.dirname(root))
    # news goes first, the one that gets old soonest
    ok.sort(key=lambda x: (json.load(open(x[0] + "/script.json")).get("expires", "9"), x[0]))
    return next((d for d, s in ok if s != last), ok[0][0] if ok else "")


def due(root="video", now=None, a_day=5, ahead=3):
    now = now or datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None); recent = waiting = 0
    for f in glob.glob(root + "/done*/*/uploaded.json"):
        t = json.load(open(f)).get("uploaded_at_utc"); waiting += not os.path.exists(os.path.dirname(f) + "/published.json")
        recent += bool(t) and (now - datetime.datetime.fromisoformat(t).replace(tzinfo=None)).total_seconds() < 86400
    return recent < a_day and waiting < ahead


if __name__ == "__main__":
    if sys.argv[1] == "next":
        print(next_folder())
    else:
        sys.exit(0 if due() else 1)
