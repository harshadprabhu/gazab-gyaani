"""Build the daily long videos (about 3.5 to 4 minutes, widescreen 16:9) from the fact-checked Shorts.

Each long video joins 6 Shorts on one theme (space, animals, body, India, inventions, food and
nature, science), with a funny opening, a short joke before each fact, and a closing question.
Every fact line, caption and source comes unchanged from its Short, so nothing new is claimed;
only the jokes between facts are new, and they state no facts.
usage: python3 video/tools/mk_long.py   (writes video/queue_long/LNN-theme/script.json)
"""
import json, os, re, shutil
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
Q, L = os.path.join(V, "queue"), os.path.join(V, "queue_long")
PER = 6
BASE = {"#GazabGyaani", "#FunFacts", "#ScienceFacts", "#HindiFacts", "#Shorts"}

THEMES = [  # (key, hashtags that put a Short in it)
    ("space", {"#Space", "#NASA", "#Moon", "#Planets", "#Sun", "#Saturn", "#Mars", "#Venus", "#Neptune", "#Jupiter",
               "#ISRO", "#Titan", "#Uranus", "#Mercury", "#Pluto", "#Apollo"}),
    ("body", {"#HumanBody", "#Brain", "#Eyes", "#Health", "#Skin", "#Smell", "#Bones", "#Heart", "#Goosebumps", "#Yawning"}),
    ("animals", {"#Animals", "#Ocean", "#Birds", "#Insects", "#Wildlife", "#Dolphins", "#Shark", "#Elephant", "#Cow",
                 "#Koala", "#Bees", "#Ants", "#Goat", "#SeaTurtle", "#KangarooRat", "#Crow", "#Cats", "#Hummingbird"}),
    ("india", {"#India", "#IndianHistory", "#IndianRailways", "#Maharashtra", "#Meghalaya", "#Delhi", "#Odisha",
               "#Karnataka", "#Bihar", "#WestBengal", "#Sundarbans", "#Nalanda", "#QutubMinar", "#GolGumbaz",
               "#Chilika", "#PINCode", "#IndiaPost", "#Turmeric", "#Haldi"}),
    ("tech", {"#Technology", "#Internet", "#Invention", "#Computer", "#Email", "#SMS", "#Emoji", "#Keyboard",
              "#QWERTY", "#Barcode", "#Bluetooth", "#History"}),
    ("food", {"#Food", "#Plants", "#Nature", "#Trees", "#Coffee", "#Chocolate", "#Banana", "#Honey"}),
]
T = {  # per theme: title words, Hinglish title, funny opening (Hindi, English captions)
    "space": ("SPACE", "Space ke 6 gazab facts jo dimaag ghuma denge! 🪐",
              "नमस्ते दोस्तों! आज हम चलेंगे, अंतरिक्ष की सैर पर। सीट बेल्ट बाँध लो, क्योंकि ये छह फ़ैक्ट्स, आपका दिमाग़, ग्रहों की तरह घुमा देंगे!",
              ["Hello friends! Today we're off to SPACE.", "Seat belts on! These 6 facts", "will spin your brain like a planet!"]),
    "body": ("YOUR BODY", "Aapke body ke 6 gazab facts! 🧠",
             "नमस्ते दोस्तों! आज की कहानी, आपके अपने शरीर की है। जो चीज़ रोज़ साथ रहती है, उसी के बारे में, इतना कुछ पता नहीं था!",
             ["Hello friends! Today's story is about", "YOUR OWN BODY.", "It's with you daily, yet so full of surprises!"]),
    "animals": ("ANIMALS", "Janwaron ke 6 gazab facts! 🐾",
                "नमस्ते दोस्तों! आज जानवरों की दुनिया में, चलते हैं। ये जानवर इतने कमाल हैं, कि इनके सामने, सुपरहीरो भी, शर्मा जाएँ!",
                ["Hello friends! Into the ANIMAL world today.", "These animals are so amazing,", "even superheroes would feel shy!"]),
    "india": ("INDIA", "Bharat ke 6 gazab facts! 🇮🇳",
              "नमस्ते दोस्तों! आज बात, अपने भारत की। सुनकर, सीना चौड़ा हो जाएगा, और शायद, थोड़ा सा मुँह भी खुला रह जाएगा!",
              ["Hello friends! Today it's all about INDIA.", "Your chest will swell with pride,", "and your jaw may drop a little!"]),
    "tech": ("INVENTIONS", "Inventions aur history ke 6 gazab facts! 💡",
             "नमस्ते दोस्तों! आज हम, टाइम मशीन में बैठकर, उन चीज़ों की कहानी सुनेंगे, जिन्हें हम, रोज़ बिना सोचे, इस्तेमाल करते हैं!",
             ["Hello friends! Hop into our TIME MACHINE", "for the stories behind things", "we use every day without thinking!"]),
    "food": ("FOOD & NATURE", "Khaane aur nature ke 6 gazab facts! 🍌",
             "नमस्ते दोस्तों! आज की प्लेट में, खाना भी है, और कुदरत भी। तो भूख लगे, तो हमें दोष मत देना!",
             ["Hello friends! Today's plate has", "FOOD and NATURE.", "If you get hungry, don't blame us!"]),
    "mixed": ("MIXED", "6 gazab facts jo sach mein sach hain! 🤯",
              "नमस्ते दोस्तों! आज का मेन्यू है, मिक्स वेज! हर फ़ैक्ट, अलग स्वाद का, पर सब, एक से बढ़कर एक!",
              ["Hello friends! Today's menu: MIXED VEG!", "Every fact a different flavour,", "each one better than the last!"]),
}
NUM_HI = ["एक", "दो", "तीन", "चार", "पाँच", "छह"]
JOKES = [  # short funny lines before each fact; they state no facts
    ("नंबर {n}! इसे सुनकर, आप भी बोलोगे, गज़ब!", "Number {n}! You'll say: GAZAB!"),
    ("नंबर {n}! ये वाला, दोस्तों को सुनाना, पक्का!", "Number {n}! Tell this one to your friends!"),
    ("नंबर {n}! कुर्सी पकड़ के बैठो!", "Number {n}! Hold on to your chair!"),
    ("नंबर {n}! इसे सुनकर, चाय भी ठंडी हो जाएगी!", "Number {n}! Your tea will go cold!"),
    ("नंबर {n}! ये वाला, मेरा फ़ेवरेट है!", "Number {n}! This one's my favourite!"),
    ("नंबर {n}! और आख़िरी, पर सबसे मज़ेदार!", "Number {n}! The last, and the most fun!"),
]
OUTRO = ("तो ये थे, आज के छह गज़ब फ़ैक्ट्स! इनमें से, आपका फ़ेवरेट कौन सा था? कमेंट में, नंबर लिखकर बताओ!",
         ["Those were today's 6 GAZAB facts!", "Which one was your favourite?", "Comment its NUMBER below!"])
END_HI = "ऐसे ही गज़ब और सच्चे फ़ैक्ट्स के लिए, गज़ब ज्ञानी को सब्सक्राइब और फ़ॉलो करना मत भूलिए!"
END_CAP = ["For more amazing true facts,", "subscribe & follow GAZAB GYAANI!"]
DYK = "क्या आप जानते हैं?"

def theme_of(s):
    tags = set(s["post"]["hashtags"]) - BASE
    for key, ts in THEMES:
        if tags & ts: return key
    return "mixed"

def first_q(lines):
    for l in lines:
        if l["scene"].get("clip_query"): return l["scene"]["clip_query"]
    return "colorful abstract"

def build():
    shorts = []
    for f in sorted(os.listdir(Q)):
        p = os.path.join(Q, f, "script.json")
        if os.path.exists(p): shorts.append((f, json.load(open(p))))
    groups = {}
    for f, s in shorts: groups.setdefault(theme_of(s), []).append((f, s))
    chunks, rest = [], []
    for key, items in groups.items():
        n = len(items) // PER * PER
        chunks += [(key, items[i:i + PER]) for i in range(0, n, PER)]
        rest += items[n:]
    chunks += [("mixed", rest[i:i + PER]) for i in range(0, len(rest) // PER * PER, PER)]
    chunks.sort(key=lambda c: min(f for f, _ in c[1]))  # roughly follow the Shorts' order
    if os.path.isdir(L): shutil.rmtree(L)
    for i, (key, items) in enumerate(chunks, 1):
        word, title, intro_hi, intro_cap = T[key]
        lines = [{"hi": intro_hi, "cap": intro_cap,
                  "scene": {"type": "text", "y": 640, "clip_dim": 0.4, "clip_query": first_q(items[0][1]["lines"]), "zoom": [1.0, 1.1],
                            "lines": [{"text": "6 GAZAB FACTS", "size": "big", "color": "accent", "at": 0.1},
                                      {"text": word, "size": "mid", "color": "white", "at": 0.35, "dy": 190}]}}]
        sources, facts, clips = [], [], []
        for j, (f, s) in enumerate(items):
            jh, jc = JOKES[j]
            body = [dict(l) for l in s["lines"][:-1]]  # the Short's own end line is left out
            for l in body:  # pictures stay with their Short's folder, so long videos use clips and graphics only
                if l["scene"].get("img"): l["scene"] = {k: v for k, v in l["scene"].items() if k != "img"}
            clips += [c for c in s.get("clips", []) if c not in clips]
            lines.append({"hi": jh.format(n=NUM_HI[j]), "cap": [jc.format(n=j + 1)],
                          "scene": {"type": "text", "y": 820, "clip_dim": 0.55, "clip_query": first_q(body), "zoom": [1.0, 1.08],
                                    "lines": [{"text": f"#{j + 1}", "size": "huge", "color": "accent", "at": 0.05}]}})
            h0 = body[0]["hi"]
            if h0.startswith(DYK):
                body[0] = dict(body[0], hi=h0[len(DYK):].strip(), cap=[c for c in body[0]["cap"] if c.strip().lower() != "did you know?"] or body[0]["cap"])
            lines += body
            sources += [x for x in s["sources"] if x not in sources]
            facts.append(re.sub(r"\s*#Shorts\s*$", "", s["post"]["title"]).strip())
        lines.append({"hi": OUTRO[0], "cap": OUTRO[1],
                      "scene": {"type": "text", "y": 640, "clip_dim": 0.45, "clip_query": first_q(items[-1][1]["lines"]),
                                "lines": [{"text": "YOUR FAVOURITE?", "size": "big", "color": "accent", "at": 0.1},
                                          {"text": "COMMENT 1 TO 6!", "size": "mid", "color": "white", "at": 0.4, "dy": 190}]}})
        lines.append({"hi": END_HI, "cap": END_CAP, "scene": {"type": "end", "clip_query": first_q(items[0][1]["lines"])}})
        th = items[0][1]["theme"]
        tags = []
        for _, s in items: tags += [h for h in s["post"]["hashtags"] if h not in BASE and h not in tags]
        desc = ("Aaj ke 6 gazab facts:\n" + "\n".join(f"{k + 1}. {t}" for k, t in enumerate(facts)) +
                "\n\nAapka favourite kaun sa tha? Comment mein number likho!")
        sc = {"slug": f"long-{key}-{i:02d}", "topic": f"Six fact-checked facts on {key}, joined from Shorts: " + "; ".join(f for f, _ in items),
              "format": "landscape", "voice": items[0][1]["voice"], "style": "real-clips", "caption_y": 1640,
              "theme": th, "credit_line": "Videos: free stock clips (free license)", "images": [], "clips": clips,
              "sources": sources, "lines": lines,
              "cover": {"line": 0, "t": 2.5, "y": 1250, "lines": [{"text": "6 GAZAB FACTS", "size": 210},
                                                                  {"text": word, "size": 190, "color": "accent"}]},
              "post": {"title": title, "description": desc,
                       "hashtags": tags[:8] + ["#GazabGyaani", "#FunFacts", "#ScienceFacts", "#HindiFacts"]},
              "from_shorts": [f for f, _ in items]}
        d = os.path.join(L, f"L{i:02d}-{key}")
        os.makedirs(d); json.dump(sc, open(os.path.join(d, "script.json"), "w"), ensure_ascii=False, indent=1)
    return chunks

if __name__ == "__main__":
    ch = build()
    for i, (k, items) in enumerate(ch, 1): print(f"L{i:02d}-{k}: " + ", ".join(f[:3] for f, _ in items))
