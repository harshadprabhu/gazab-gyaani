#!/usr/bin/env python3
"""The owner's do and don't that a machine can check in a script, before GitHub spends an hour on it (rules: .claude/skills/gazab-video/SKILL.md).
usage: rules.py NAME [NAME ...]     says what is wrong; exit code 1 when something is
       rules.py pick < names.json   JSON list of the names that keep the rules; what is wrong with the others goes to the log
Videos before W38 were made under older rules: for them only "nobody twice" (from W33 on) is checked."""
import collections, glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CROWD = {"cheer", "laugh", "laughbig"}  # voices of a crowd: never over somebody's words
SITTING = {"sit", "sitTalk", "nod"}; SEATS = {"chair", "sofa", "bed", "auto", "biplane"}  # stage.js fits chair and sofa to the person who sits there
LAUGH = {"laugh", "laughbig"}  # the public after a joke: voice_fun.py leaves room for it, effects.py chooses which laugh


def bodies():
    """Which body each person of cast.js has: two with the same one look like twins."""
    src = open(ROOT + "/video/engine3d/cast.js", encoding="utf-8").read(); src = src[src.index("export const WHO = {"):src.index("export function named")]
    return dict(re.findall(r"(\w+): \['([\w-]+)'", src))


def holdable():
    """What a hand can really close round (HOLD in stage.js): everything else would float."""
    src = open(ROOT + "/video/engine3d/stage.js", encoding="utf-8").read(); src = src[src.index("const HOLD = {") + 14:]; return set(re.findall(r"(\w+): \{[^{}]*\}", src[:src.index("} };") + 1]))


def problems(s, name, body=None):
    n = re.match(r"W(\d+)", name); n = int(n[1]) if n else 0; body = body or bodies(); out = []; who = set()
    if n < 33: return out
    for l in s["lines"]:
        sc = l.get("scene") or {}; crowd = sc.get("crowd") or {}; c = [a["as"] for a in sc.get("cast", [])] + crowd.get("who", []); who |= set(c); at = l["id"] + ": "
        if len(c) != len({body.get(x, x) for x in c}): out.append(at + "the same person twice in one picture: " + ", ".join(c))
        if crowd and len(crowd.get("who", [])) < crowd.get("n", 9): out.append(at + "name everybody in the crowd (\"who\")")
        if n < 38: continue
        parts = len(l.get("say") or [0]); ends = sum(bool(re.search(r"[.!?…]$", x.strip())) for x in l["cap"].split("|"))
        if ends < parts: out.append(at + f"{parts} voices but only {ends} caption parts end with . ! or ?: words would stay on another face")
        both = {a.get("hold") for a in sc.get("cast", [])} & {p["is"] for p in sc.get("props", [])}
        if both: out.append(at + "in the hand and a second time in the picture: " + ", ".join(sorted(both)))
        for a in sc.get("cast", []):
            near = [p for p in sc.get("props", []) if p["is"] in SEATS and abs(p.get("at", [0, 0, 0])[0] - a["at"][0]) < 1.4]
            if {a.get("do"), a.get("then", {}).get("do")} & SITTING and not near: out.append(at + f"{a['as']} sits on nothing: put a chair or a sofa there")
            if a.get("hold") and a["hold"] not in holdable(): out.append(at + f"nobody can hold this in a real grip yet: {a['hold']}")
        for x in l.get("fx", []):
            if not os.path.exists(f"{ROOT}/video/sounds/{x['is']}{1 if x['is'] in LAUGH else ''}.ogg"): out.append(at + f"no such sound: {x['is']}")
            if x["is"] in CROWD and not x.get("after"): out.append(at + f"crowd voices ({x['is']}) over somebody's words")
        for x in l.get("fx", []):
            if x.get("react") and (x["react"] not in [a["as"] for a in sc.get("cast", [])] or x["is"] not in LAUGH): out.append(at + f"{x['react']} cannot react: not in the picture, or no laugh there")
        if "punch" in sc and not any(x["is"] in LAUGH and x.get("on") == sc["punch"] for x in l.get("fx", [])): out.append(at + "a punch without the public laughing after it")
    twins = [b for b, k in collections.Counter(body.get(x, x) for x in who).items() if k > 1]
    if twins: out.append("two people with the same body: " + ", ".join(sorted(x for x in who if body.get(x, x) in twins)))
    if n < 38: return out
    if not s.get("science"): out.append("no science fact (\"science\")")
    if n >= 42 and not s.get("hold"):  # the recipe of W42 (.claude/skills/gazab-video/RECIPE.md)
        P = [p for l in s["lines"] for p in l.get("say") or [["narrator", l.get("hi", "")]]]; X = [x for l in s["lines"] for x in l.get("fx", [])]
        if n == 42 and (P[0][0] == "narrator" or len(P[0][1]) > 45): out.append("the first words belong to a character and are short (at most 45 letters)")
        if n == 42 and not any(x["is"] in LAUGH and x.get("on") == 0 for x in s["lines"][0].get("fx", [])): out.append("no laugh right after the first joke")
        if sum(p[0] == "narrator" for p in P) * 2 > len(P): out.append("the narrator speaks more than half: let the characters say it")
        if sum(bool(x.get("react")) for x in X) < 3: out.append("show the face the joke hits (\"react\") in at least 3 laughs")
        if sum(x["is"] == "laughbig" for x in X) > 3: out.append("more than 3 big laughs")
    if n >= 39 and n != 42 and not s.get("hold"):  # the what-if question first (owner, 31 December 2026: "you have totally forgot the initial line of what if videos")
        first = (s["lines"][0].get("say") or [["narrator", s["lines"][0].get("hi", "")]])[0][1]
        if not first.startswith("अगर") or not first.rstrip().endswith("?") or len(first) > 75: out.append("the first line is the what-if question: \"Agar ..., toh ...?\" (at most 75 letters)")
        if not any(x["is"] in LAUGH and x.get("on", 9) <= 1 for x in s["lines"][0].get("fx", [])): out.append("no laugh right after the what-if question or the first answer to it")
    if n >= 39 and n != 42 and not s.get("hold"):  # under a minute, the ending of 3.5 s included (owner, 31 December 2026); measured on W39: 17.6 letters a second
        P = [p for l in s["lines"] for p in l.get("say") or [["narrator", l.get("hi", "")]]]; laughs = sum({"laugh": 1.7, "laughbig": 2.6}.get(x["is"], 0) for l in s["lines"] for x in l.get("fx", []))
        if (sec := sum(len(p[1]) for p in P) / 18 + laughs + .15 * len(P)) > 58: out.append(f"about {sec + 3.5:.0f} s: every video stays under 60 s, take out whole jokes or scenes (about 800 letters, 18 spoken parts, 5 or 6 laughs)")
    if n >= 39:
        early = " ".join(l.get("hi", "") for l in s["lines"][:2]); about = s.get("about") or []
        if len(about) < 2: out.append("say in \"about\" what the story is about and the thing from everybody's life it belongs to (two words, as they are spoken)")
        out += [f"nobody would know what it is about: \"{w}\" is not said in the first two scenes" for w in about if w not in early]
    if not s.get("sources") or not all(x.get("name") and x.get("url", "").startswith("https://") for x in s["sources"]): out.append("every source needs a name and an https link")
    if sum(len(l.get("fx", [])) for l in s["lines"]) < 8: out.append("fewer than 8 sound effects")
    if not any("punch" in (l.get("scene") or {}) for l in s["lines"]): out.append("no punch on the best joke")
    if not 5 <= sum(x["is"] in LAUGH for l in s["lines"] for x in l.get("fx", [])) <= 10: out.append("the public should laugh after 5 to 10 jokes")
    if sum("match" in (l.get("scene") or {}) for l in s["lines"]) < 3: out.append("fewer than 3 match cuts")
    return out


def look(name): return problems(json.load(open(f"{ROOT}/video/whatif/{name}/script.json", encoding="utf-8")), name)


if __name__ == "__main__":
    names = json.load(sys.stdin) if sys.argv[1:] == ["pick"] else sys.argv[1:]; bad = {n: p for n in names if (p := look(n))}
    for n, p in bad.items(): print(f"NOT MADE, it breaks a rule: {n}\n  - " + "\n  - ".join(p), file=sys.stderr)
    if sys.argv[1:] == ["pick"]: print(json.dumps([n for n in names if n not in bad]))
    else: print("Rules kept" if not bad else "PROBLEM"); sys.exit(bool(bad))
