"""Tighten a Short so it holds viewers: usage punch.py script.json out.json

Works on both the Hindi and the English version, and running it twice changes nothing more.
- The spoken "Did you know?" opener goes: the first words are now the fact itself.
- The first scene's big words are on screen from the first frame instead of popping in after 1 to 2 seconds.
- The sign-off is one short line, so the video ends (and loops) sooner.
Long widescreen videos are left as they are.
"""
import json, re, sys

HI_OPENER = re.compile(r"^\s*क्या आप जानते हैं\s*[?,।!]\s*")
CTA_HI, CTA_CAP = "ऐसे ही सच्चे फ़ैक्ट्स के लिए, गज़ब ज्ञानी को फ़ॉलो करें!", ["Follow GAZAB GYAANI", "for more true facts!"]

def punch(s):
    if s.get("format") == "landscape" or not s.get("lines"): return s
    first = s["lines"][0]
    hi, cap = first["hi"], first["cap"]
    if HI_OPENER.match(hi) and len(cap) > 1 and cap[0].strip().lower() == "did you know?":
        rest = HI_OPENER.sub("", hi)
        if rest:
            first["hi"], first["cap"] = rest, cap[1:]
    sc = first.get("scene", {})
    # a start time before the scene begins means the pop-in is already finished on frame one
    if sc.get("title"): sc["title_at"] = -1
    elif sc.get("lines"): sc["lines"][0]["at"] = -1
    last = s["lines"][-1]
    if last.get("scene", {}).get("type") == "end" and "GAZAB GYAANI" in " ".join(last["cap"]):
        last["hi"], last["cap"] = CTA_HI, list(CTA_CAP)
    return s

if __name__ == "__main__":
    s = punch(json.load(open(sys.argv[1], encoding="utf-8")))
    json.dump(s, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
