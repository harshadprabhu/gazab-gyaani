"""English versions of the Gazab Gyaani scripts, for YouTube (whose automatic dubbing turns an English
video into about 20 languages).

The English narration of each line comes from that line's English caption chunks ("cap"), which were
written alongside the checked Hindi line, so the English video says what the captions show.
  english.py script.json out.json   writes a copy whose lines speak English ("speak_en"), with an English post
"""
import json, re, sys

ACR = {"NASA", "ISS", "DNA", "UNESCO", "PIN", "QWERTY", "CERN", "ISRO", "USA", "UK", "UCL", "SRI", "QR", "SMS", "CO₂",
       "ESA", "TV", "AI", "ID", "OK", "GPS", "BCE", "CE", "BC", "AD", "IBM", "NTT", "MOMA", "SIG", "PNAS", "USGS", "AC"}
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
    t = re.sub(r"(\d)\s*x\b", r"\1 times", t)
    t = re.sub(r"(\d)\s*(km|kilometres|kilometers)\b", r"\1 kilometres", t)
    t = re.sub(r"(\d)\s*m\b", r"\1 metres", t)
    t = re.sub(r"(\d)\s*h\b", r"\1 hours", t)
    t = re.sub(r"(\d)\s*min\b", r"\1 minutes", t)
    t = re.sub(r"(\d)\s*[-–]\s*(\d)", r"\1 to \2", t)
    ORD = {"1st": "first", "2nd": "second", "3rd": "third", "4th": "fourth", "5th": "fifth", "6th": "sixth", "7th": "seventh",
           "8th": "eighth", "9th": "ninth", "10th": "tenth", "13th": "thirteenth", "19th": "nineteenth", "20th": "twentieth"}
    t = re.sub(r"\b(\d+)(st|nd|rd|th)\b", lambda m: ORD.get(m.group(0).lower(), words(m.group(1)) + "th"), t, flags=re.I)
    t = re.sub(r"\bcm\b", "centimetres", t)
    t = re.sub(r"#(\d)", r"number \1", t)
    t = re.sub(r"\d[\d,]*(?:\.\d+)?", num_text, t)
    def fixcase(m):
        w = m.group(0)
        return w if w in ACR or len(w) < 2 else w.capitalize()
    t = re.sub(r"[A-Z][A-Z'’]+(?:[A-Z])?", fixcase, t)
    t = re.sub(r"[^\w\s.,!?'’;:()-]", " ", t)   # emoji and symbols out
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), t)
    return t

def line_en(cap):
    return speakable(" ".join(c.strip() for c in cap))

def title_case(s):
    s = " ".join(w if w in ACR else w.capitalize() if w.isupper() and len(w) > 1 else w for w in s.split())
    return s[:1].upper() + s[1:]

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
THEME_EN = {"space": "Space", "body": "Human Body", "animals": "Animal", "india": "India", "tech": "Invention",
            "food": "Food and Nature", "mixed": "Mind-Blowing"}

def post_en(s, short_titles=None):
    hp = s["post"]
    emo = "".join(EMOJI.findall(hp.get("title", "")))[:2]
    tags = [h for h in hp.get("hashtags", []) if h != "#HindiFacts"]
    if s.get("format") == "landscape":
        key = s["slug"].split("-")[1]
        title = f"6 Amazing {THEME_EN.get(key, 'Fun')} Facts You Won't Believe! {emo}".strip()
        desc = "Today's 6 amazing facts:\n" + "\n".join(f"{i + 1}. {t}" for i, t in enumerate(short_titles or [])) + \
               "\n\nWhich one was your favourite? Comment its number!"
    else:
        cover = " ".join(l["text"] for l in s.get("cover", {}).get("lines", []))
        title = (title_case(cover) + " " + emo).strip() + " #Shorts"
        desc = s.get("topic", "")
        desc = desc[0].upper() + desc[1:] if desc else ""
        desc += "\n\nFollow Gazab Gyaani for more amazing true facts!"
    if "#EnglishFacts" not in tags: tags = tags + ["#AmazingFacts"]
    return {"title": title[:100], "description": desc, "hashtags": tags}

def english_copy(s, short_titles=None):
    e = json.loads(json.dumps(s))
    for l in e["lines"]:
        l["speak_en"] = line_en(l["cap"])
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
