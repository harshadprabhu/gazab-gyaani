"""Choose the next "what if" or true-story video for the Daily video job.
  pick_whatif.py next   prints a folder in video/whatif/ whose script.json says "approved": true; two true stories, then one "what if"
  pick_whatif.py due    exit code 1 when 3 were uploaded since YouTube's daily quota was reset (midnight in California),
                        or one already waits to go public. How many go public a day is set in slots.py.
"""
import datetime, glob, json, os, sys, zoneinfo


def style(s):
    return s.get("style", "whatif")


def last_styles(root, n=2):
    """Styles of the last n uploads, newest first."""
    up = []
    for f in glob.glob(root + "/done/*/uploaded.json"):
        p = os.path.dirname(f) + "/script.json"
        if os.path.exists(p): up.append((json.load(open(f)).get("uploaded_at_utc", ""), style(json.load(open(p)))))
    return [s for _, s in sorted(up, reverse=True)[:n]]


def next_folder(root="video/whatif"):
    ok = [(d.rstrip("/"), json.load(open(d + "script.json"))) for d in sorted(glob.glob(root + "/*/")) if os.path.exists(d + "script.json")]
    today = datetime.date.today().isoformat()
    ok = [(d, s) for d, s in ok if s.get("approved") is True and s.get("expires", "9") >= today]
    ok = [(d, s) for d, s in ok if s.get("kind") != "whatif" or s.get("sources")]  # the owner's rule (30 December 2026): no science source, no video
    want = "whatif" if last_styles(os.path.dirname(root)) == ["true", "true"] else "true"  # two stories, then one "what if" with sums
    # news goes first, the one that gets old soonest; then scripts marked "first"; then by name
    ok.sort(key=lambda x: (x[1].get("expires", "9"), not x[1].get("first"), x[0]))
    return next((d for d, s in ok if style(s) == want), ok[0][0] if ok else "")


def held(p):
    return os.path.exists(p) and bool(json.load(open(p)).get("hold"))


def due(root="video", now=None, a_day=3, ahead=1):
    now = now or datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None); recent = waiting = 0; pt = zoneinfo.ZoneInfo("America/Los_Angeles")
    day = lambda t: t.replace(tzinfo=datetime.timezone.utc).astimezone(pt).date()
    for f in glob.glob(root + "/done*/*/uploaded.json"):
        t = json.load(open(f)).get("uploaded_at_utc"); waiting += not os.path.exists(os.path.dirname(f) + "/published.json") and not held(os.path.dirname(f) + "/script.json")
        recent += bool(t) and day(datetime.datetime.fromisoformat(t).replace(tzinfo=None)) == day(now)
    return recent < a_day and waiting < ahead


if __name__ == "__main__":
    if sys.argv[1] == "next":
        print(next_folder())
    else:
        sys.exit(0 if due() else 1)
