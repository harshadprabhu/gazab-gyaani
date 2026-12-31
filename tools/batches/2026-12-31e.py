"""W39 opens with the what-if question again (owner, 31 December 2026: "you have totally forgot the initial line of what if videos"): "Agar ... toh?" first, the joke right after it.
The answer of the inventor in the first scene goes, so that the video stays under a minute."""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from whatif_write import *
f = os.path.join(ROOT, "W39-dada-and-the-ghost-bell", "script.json"); d = json.load(open(f)); l = d["lines"][0]; assert l["id"] == "hook" and len(l["say"]) == 3
l["say"] = [["narrator", "अगर सिग्नल, किसी के पेट के आर पार जाए, तो क्या होगा?"], l["say"][0], l["say"][2]]; l["hi"] = " ".join(t for _, t in l["say"])
c = l["cap"].split(" | "); l["cap"] = " | ".join(["Agar signal,", "kisi ke pet ke", "aar paar jaaye,", "toh kya hoga?"] + c[:2] + c[5:])
l["fx"] = [{"is": "spark", "on": 0, "plus": .3, "vol": .4}, {"is": "boing", "on": 1, "plus": -.1, "vol": .4}, {"is": "laugh", "on": 1, "after": True, "react": "uncle", "face": "smug"}]
l["scene"]["big"] = [{"text": "PET KE AAR PAAR?!", "at": .03, "end": .5, "size": 115}, {"text": "WIRELESS KI KAHAANI", "at": .7, "end": .99, "size": 105}]
l["scene"]["props"].append({"is": "waves", "at": [.62, 1.0, -.45], "r": 2.2, "color": 16761370})  # the question is seen, not only heard: the signal goes through his belly
d["title"] = "Agar Signal Pet Ke Aar Paar Jaaye Toh?! 😳📡😂"; d["post"]["title"] = d["title"] + " #shorts"
json.dump(d, open(f, "w"), ensure_ascii=False, indent=1)
