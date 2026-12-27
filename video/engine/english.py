"""English versions of the Gazab Gyaani scripts, for YouTube (whose automatic dubbing turns an English
video into about 20 languages).

The English narration of each line comes from that line's English caption chunks ("cap"), which were
written alongside the checked Hindi line, so the English video says what the captions show.
  english.py script.json out.json   writes a copy whose lines speak English ("speak_en"), with an English post
"""
import json, re, sys

ACR = {"QWERTY", "NASA", "ISS", "DNA", "UNESCO", "PIN", "CERN", "ISRO", "USA", "UK", "UCL", "SRI", "QR", "SMS", "CO₂",
       "ESA", "TV", "AI", "ID", "OK", "GPS", "BCE", "CE", "BC", "AD", "IBM", "NTT", "MOMA", "SIG", "PNAS", "USGS", "AC", "UV", "UAE", "CCTV", "LED", "USB", "MIT", "FM", "II", "III", "NSSDC"}
UNITS = {"km/h": "kilometres per hour", "kmph": "kilometres per hour", "kph": "kilometres per hour", "m/s": "metres per second",
         "sq km": "square kilometres", "square km": "square kilometres", "sq m": "square metres", "km": "kilometres", "cm": "centimetres", "mm": "millimetres",
         "kg": "kilograms", "m": "metres", "h": "hours", "hrs": "hours", "min": "minutes", "sec": "seconds", "ft": "feet", "g": "grams"}
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
ORDINALS = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth", 7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth",
            11: "eleventh", 12: "twelfth", 13: "thirteenth", 14: "fourteenth", 15: "fifteenth", 16: "sixteenth", 17: "seventeenth",
            18: "eighteenth", 19: "nineteenth", 20: "twentieth", 30: "thirtieth"}

def ordinal(n):
    n = int(n)
    if n in ORDINALS: return ORDINALS[n]
    if 20 < n < 100: return TENS[n // 10] + "-" + ORDINALS[n % 10] if n % 10 else TENS[n // 10][:-1] + "ieth"
    return words(n) + "th"
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()

def words(n):
    n = int(n)
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
    if n < 1000: return ONES[n // 100] + " hundred" + (" " + words(n % 100) if n % 100 else "")
    for big, name in ((10 ** 12, "trillion"), (10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= big: return words(n // big) + " " + name + (" " + words(n % big) if n % big else "")

def year(n):
    n = int(n)
    if 2000 <= n <= 2009: return words(n)
    hi, lo = divmod(n, 100)
    return words(hi) + (" hundred" if lo == 0 else (" oh " + ONES[lo] if lo < 10 else " " + words(lo)))

def num_text(m):
    s = m.group(0)
    if "." in s and not s.endswith("."):
        a, b = s.replace(",", "").split(".", 1)
        return words(a) + " point " + " ".join(ONES[int(d)] for d in b)
    plain = s.replace(",", "")
    if "," not in s and len(plain) == 4 and 1000 <= int(plain) <= 2099: return year(plain)
    return words(plain)

def speakable(text):
    t = text.replace("&", " and ").replace("°C", " degrees Celsius").replace("°F", " degrees Fahrenheit").replace("°", " degrees")
    t = re.sub(r"(\d)%", r"\1 percent", t)
    t = re.sub(r"\$\s*(\d[\d,]*(?:\.\d+)?)(\s+(?:million|billion|trillion))?", r"\1\2 dollars", t, flags=re.I)
    t = re.sub(r"\b1/(\d+)(?:th)?\b", lambda m: "one half" if m.group(1) == "2" else "one " + ordinal(m.group(1)), t)
    t = re.sub(r"(\d)\s*x\s*(\d)", r"\1 by \2", t)
    t = re.sub(r"(\d)\s*x\b", r"\1 times", t)
    t = re.sub(r"\bvs\b\.?", "versus", t, flags=re.I)
    t = re.sub(r"\bMark II\b", "Mark Two", t, flags=re.I)
    # units, only right after a number ("15 CM", "2,000 km/h"), longest first
    unit = "|".join(re.escape(u) for u in sorted(UNITS, key=len, reverse=True))
    t = re.sub(r"(\d(?:\s+(?:million|billion))?)\s*(" + unit + r")\b", lambda m: m.group(1) + " " + UNITS[m.group(2).lower()], t, flags=re.I)
    t = re.sub(r"(\d)³", r"\1 cubed", t).replace("²", " squared").replace("+", " plus ").replace("=", " equals ")
    t = re.sub(r"\bkm/h\b", "kilometres per hour", t, flags=re.I)
    t = re.sub(r"\b1 (kilometre|metre|centimetre|millimetre|kilogram|gram|second|minute|hour)s\b", r"1 \1", t)
    t = re.sub(r"(\d)\s*[-–]\s*(\d)", r"\1 to \2", t)
    t = re.sub(r"\b(?:the )?(\d{1,2}) (" + MONTHS + r")\b", lambda m: "the " + ordinal(m.group(1)) + " of " + m.group(2).capitalize(), t, flags=re.I)
    t = re.sub(r"\b(\d+)(st|nd|rd|th)\b", lambda m: ordinal(m.group(1)), t, flags=re.I)
    t = re.sub(r"#(\d)", r"number \1", t)
    # a comma belongs to the number only when digits follow it ("1,507"), not in "In 1947, at Harvard"
    t = re.sub(r"\d+(?:,\d{2,3})*(?:\.\d+)?", num_text, t)
    def fixcase(m):
        w = m.group(0)
        core = re.sub(r"['’].*$", "", w)          # NASA's and NASA'S keep the letters of NASA
        if core in ACR: return core + w[len(core):].lower()
        return w if len(core) < 2 and len(w) < 2 else w.capitalize()
    t = re.sub(r"\b(in|across|to|of|from|and|with) the US\b", r"\1 the U.S.", t, flags=re.I)
    t = re.sub(r"[^\W\d_a-zà-öø-ÿ]+(?:['’][A-Za-z]+)?", fixcase, t)
    t = re.sub(r"[^\w\s.,!?'’;:()-]", " ", t)   # emoji and symbols out
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), t)
    return t

def line_en(cap):
    return speakable(" ".join(c.strip() for c in cap))

TITLE_WORDS = {"YOUTUBE": "YouTube", "KM": "km", "CM": "cm", "MM": "mm", "KM/H": "km/h", "CHATGPT": "ChatGPT", "SEC": "Sec"}
def title_case(s):
    s = re.sub(r"\b1 LAKH\b", "100,000", s, flags=re.I)   # lakh is not understood outside South Asia
    def one(w):
        m = re.match(r"^(\W*)(.*?)(['’][A-Za-z]+)?(\W*)$", w)
        pre, core, poss, post = m.group(1), m.group(2), m.group(3) or "", m.group(4)
        if core.upper() in TITLE_WORDS: return pre + TITLE_WORDS[core.upper()] + poss.lower() + post
        if core in ACR or "°" in core: return pre + core + poss.lower() + post
        return w.capitalize() if w.isupper() and len(w) > 1 else w
    s = " ".join(one(w) for w in s.split())
    return s[:1].upper() + s[1:]

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
THEME_EN = {"space": "Space", "body": "Human Body", "animals": "Animal", "india": "India", "tech": "Invention",
            "food": "Food and Nature", "mixed": "Mind-Blowing"}

# ?sub_confirmation=1 opens YouTube's own "Subscribe?" box
SUB_LINE = "Subscribe for a new amazing true fact every day: https://www.youtube.com/@gazabgyani?sub_confirmation=1"

def post_en(s, short_titles=None):
    hp = s["post"]
    emo = "".join(EMOJI.findall(hp.get("title", "")))[:2]
    tags = [h for h in hp.get("hashtags", []) if h != "#HindiFacts"]
    if s.get("format") == "landscape":
        key = s["slug"].split("-")[1]
        title = f"6 Amazing {THEME_EN.get(key, 'Fun')} Facts You Won't Believe! {emo}".strip()
        desc = "Today's 6 amazing facts:\n" + "\n".join(f"{i + 1}. {t}" for i, t in enumerate(short_titles or [])) + \
               "\n\nWhich one was your favourite? Comment its number!\n\n" + SUB_LINE
    else:
        cover = " ".join(l["text"] for l in s.get("cover", {}).get("lines", []))
        title = (title_case(cover) + " " + emo).strip() + " #Shorts"
        desc = s.get("topic", "")
        desc = desc[0].upper() + desc[1:] if desc else ""
        desc += "\n\n" + SUB_LINE
    if "#EnglishFacts" not in tags: tags = tags + ["#AmazingFacts"]
    return {"title": title[:100], "description": desc, "hashtags": tags}

def english_copy(s, short_titles=None):
    e = json.loads(json.dumps(s))
    for l in e["lines"]:
        l["speak_en"] = line_en(l["cap"])
    # the English copy goes to YouTube, where the button is Subscribe (Instagram and Facebook say Follow)
    last = e["lines"][-1]
    if last.get("scene", {}).get("type") == "end":
        last["cap"] = ["SUBSCRIBE to GAZAB GYAANI", "for more true facts!"]
        last["speak_en"] = line_en(last["cap"])
        last["scene"]["title"] = "SUBSCRIBE"
    e["lang"] = "en"
    e["post_hi"] = s["post"]
    e["post"] = post_en(s, short_titles)
    return e

if __name__ == "__main__":
    s = json.load(open(sys.argv[1]))
    titles = None
    if s.get("from_shorts"):
        import os
        base = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "..", "..")
        titles = []
        for f in s["from_shorts"]:
            for d in ("queue", "done"):
                p = os.path.join(base, d, f, "script.json")
                if os.path.exists(p): titles.append(post_en(json.load(open(p)))["title"].replace(" #Shorts", "")); break
    json.dump(english_copy(s, titles), open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
