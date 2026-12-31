"""When videos go public: at most one per time slot, 3 slots a day (India time).
  slots.py wait   finds the next free slot, waits for it (30 minutes before, it has the next video uploaded),
                  and prints slot=<name>; prints slot= when no slot is near
GitHub starts scheduled jobs late, so a run that starts up to 5 hours early waits, and one up to 90 minutes late posts at once.
The owner's rule (29 December 2026): 2 or 3 a day, one at a time, only at the best hours.
19:00 is the main time for the best video of the day, on all three platforms (31 December 2026, the owner asked to compare the studies with our own history): it lies inside
the evening that the largest study found best for Instagram, among the best three hours for Shorts, and 18:28 was the only hour at which one of our videos did well on all three.
13:00 is for a second video, 21:30 for a third. The video matters far more than the hour; look again after two weeks of posts at 19:00.
"""
import datetime as D, glob, json, os, subprocess, sys, time
SLOTS = ("13:00", "19:00", "21:30"); IST = D.timedelta(hours=5, minutes=30)
EARLY, LATE = D.timedelta(minutes=300), D.timedelta(minutes=90)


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


def fill():
    """Have the next video uploaded (the Daily video job keeps to its own limits)."""
    if os.environ.get("GH_TOKEN"): subprocess.run(["gh", "workflow", "run", "daily-video.yml", "-R", os.environ["GITHUB_REPOSITORY"], "--ref", "main", "-f", "dry_run=false", "-f", "kind=whatif", "-f", "auto=true"], stdout=sys.stderr)


if __name__ == "__main__":
    r = pick(D.datetime.now(D.timezone.utc).replace(tzinfo=None), used())
    if r and os.environ.get("AUTO_PUBLISH", "").strip().lower() == "true":
        print(f"Next slot {r[0]} India time, in {r[1] / 60:.0f} minutes", file=sys.stderr, flush=True)
        time.sleep(max(0, r[1] - 1800)); fill(); time.sleep(max(240, min(r[1], 1800))); print("slot=" + r[0])
    else:
        print("slot=")
