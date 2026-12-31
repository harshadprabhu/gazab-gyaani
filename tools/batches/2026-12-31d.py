"""W39 in under a minute, ending included (owner, 31 December 2026: "keep it under a minute all around").
Kept: the belly joke, wireless and mobile at second 6, life with a wire, the wall joke, the bell, why, whom to send it to. Gone: Dada beside the bell, the gunpowder, the Nobel prize, the next story."""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from whatif_write import *
f = os.path.join(ROOT, "W39-dada-and-the-ghost-bell", "script.json"); d = json.load(open(f)); L = {l["id"]: l for l in d["lines"]}
def keep(i, parts, caps, big=None):
    """Only these spoken parts of a line, with the captions from .. to."""
    l = L[i]; l["say"] = [l["say"][p] for p in parts]; l["hi"] = " ".join(t for _, t in l["say"]); l["cap"] = " | ".join(x for a, z in caps for x in l["cap"].split(" | ")[a:z])
    l["fx"] = [{**x, "on": parts.index(x["on"])} for x in l.get("fx", []) if x["on"] in parts]
    if "beat" in l: l["beat"] = {str(parts.index(int(k))): v for k, v in l["beat"].items() if int(k) in parts}
    if big: l["scene"]["big"] = big
keep("hook", [0, 1, 3], [(0, 5), (8, 13)], [{"text": "PET SE SIGNAL?!", "at": .03, "end": .38, "size": 125}, {"text": "WIRELESS KI KAHAANI", "at": .67, "end": .99, "size": 105}]); L["hook"]["scene"].pop("punch", None)
keep("taar", [0, 1], [(0, 7)], [{"text": "TAAR KHATAM, BAAT KHATAM!", "at": .71, "end": .99, "size": 90}])
keep("why", [0, 1], [(0, 9)]); keep("end", [0], [(0, 4)])
d["lines"] = [L[i] for i in "hook taar bet press through ring why end".split()]
json.dump(d, open(f, "w"), ensure_ascii=False, indent=1)
