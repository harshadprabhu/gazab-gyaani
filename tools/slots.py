"""When videos go public: at most one per time slot, 5 slots a day (India time).
  slots.py wait   finds the next free slot, waits for it, and prints slot=<name>; prints slot= when there is nothing to do
GitHub starts scheduled jobs late, so a run that starts up to 2.5 hours early waits, and one up to 90 minutes late posts at once.
The times: guides for India agree on 6 to 10 PM; morning and lunch cover the other two. Change them when our own numbers say so.
"""
import datetime as D, glob, json, os, sys, time
SLOTS = ("09:00", "13:00", "17:30", "19:30", "21:30"); IST = D.timedelta(hours=5, minutes=30)
EARLY, LATE = D.timedelta(minutes=150), D.timedelta(minutes=90)


def used(root="video"):
    return {json.load(open(f)).get("slot") for f in glob.glob(root + "/done*/*/published.json")}


def pick(now, taken):
    """now is UTC without a zone. Returns (slot name, seconds to wait) or None."""
    ist = now + IST
    for day in (-1, 0, 1):
        for s in SLOTS:
            h, m = map(int, s.split(":")); t = D.datetime.combine(ist.date() + D.timedelta(days=day), D.time(h, m)); name = t.strftime("%Y-%m-%dT%H:%M")
            if name not in taken and t - EARLY <= ist <= t + LATE:
                return name, max(0, (t - ist).total_seconds())
    return None


if __name__ == "__main__":
    waiting = [d for d in glob.glob("video/done*/*/") if os.path.exists(d + "uploaded.json") and not os.path.exists(d + "published.json")]
    r = pick(D.datetime.now(D.timezone.utc).replace(tzinfo=None), used()) if waiting else None
    if r and os.environ.get("AUTO_PUBLISH", "").strip().lower() == "true":
        print(f"{len(waiting)} video(s) ready. Next slot {r[0]} India time, in {r[1] / 60:.0f} minutes", file=sys.stderr, flush=True); time.sleep(r[1]); print("slot=" + r[0])
    else:
        print("slot=")
