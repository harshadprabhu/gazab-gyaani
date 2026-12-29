"""Short helpers to write video scripts (see video/whatif/GUIDE.md). A batch file does:
  from whatif_write import *
  save("W20-name", "Title", "Description", ["#Tag"], [src("Name", "https://...")], 1, [L("hook", "हिंदी", "Hinglish | caption", scene("town", ...), [0.5]), ...], style="true")
L's second value may be a list for several voices: [("narrator", "..."), ("driver", "...")].
"""
import json, os
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "video", "whatif")


def src(name, url): return {"name": name, "url": url}
def B(text, at=0, **k): return {"text": text, "at": at, **k}
def P(what, **k): return {"is": what, **k}
def C(who, at, do="stand", **k):
    if any(x.startswith("say") for x in k): raise ValueError("no speech bubbles: give L the spoken parts instead, [(\"narrator\", ...), (\"mummy\", ...)]")
    return {"as": who, "at": at, "do": do, **k}
def cam(shot, d=8, on=None, **k): return {"shot": shot, "d": d, **({"on": on} if on else {}), **k}
def scene(place, camera, **k): return {"place": place, "cam": camera, **k}


def L(id, hi, cap, sc, pops=(), **k):
    r = {"id": id, "hi": hi, "cap": cap, "pops": list(pops), **k, "scene": sc}
    if not isinstance(hi, str): r["hi"] = " ".join(t for _, t in hi); r["say"] = [list(p) for p in hi]
    return r


def save(name, title, desc, tags, sources, tune, lines, style="whatif", expires=None, approved=False, first=False):
    d = os.path.join(ROOT, name); os.makedirs(d, exist_ok=True)
    if not 2 <= len(tags) <= 4: raise ValueError("2 to 4 hashtags about this very video; #GazabGyani is added")
    post = {"title": title + " #shorts", "description": desc, "hashtags": tags + ["#GazabGyani"]}
    s = {"kind": "whatif", "style": style, "lang": "hi", "voice": {"engine": "fun", "gap_ms": 200}, "music": {"tune": tune}, "title": title, "approved": approved, "sources": sources, "post": post, "post_hi": post, "lines": lines}
    if first: s["first"] = True  # posted before the older ones
    if expires: s["expires"] = expires  # "2027-01-15": news is not posted after this day
    json.dump(s, open(d + "/script.json", "w"), ensure_ascii=False, indent=1)
