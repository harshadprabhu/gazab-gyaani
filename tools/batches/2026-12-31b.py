"""Baraat to the Sun: part two of the best video (W01). The owner's formula of 31 December 2026: a mad idea + jokes everybody already knows + real science.
The jokes are old Indian wedding jokes nobody owns (Fufaji is always angry, the card came on WhatsApp, "bas paanch minute", he was a damaad once); the lines are ours."""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from whatif_write import *
NAME = "W42-baraat-to-the-sun"
def F(what, on, plus=0, vol=.4, **k): return {"is": what, "on": on, **({"plus": plus, "vol": vol} if what not in ("laugh", "laughbig") else {"after": True}), **k}
def ha(on, who=None, face=None, big=False): return F("laughbig" if big else "laugh", on, **({"react": who, "face": face} if who else {}))
PEOPLE = ["drummer", "uncle", "cop", "aunty", "driver", "dada", "chef", "boy"]
SKY = dict(road=True)
lines = [
 L("hook", [("fufaji", "शादी का कार्ड, व्हाट्सएप पे भेजा?!"), ("mummy", "फूफाजी! शादी, सूरज पर है!"), ("fufaji", "सूरज पर?! कूलर तो है ना?!")],
   "Shaadi ka card, | WhatsApp pe bheja?! | Fufaji! | Shaadi, | Suraj par hai! | Suraj par?! | Cooler toh hai na?!",
   scene("town", cam("front", 7, [0, 1.35, 0]), time="dusk", cast=[C("fufaji", [-.72, .4], "arms", face=22, angry=True), C("mummy", [.75, .45], "talk", face=-25)], crowd={"n": 8, "do": "bhangra", "z": -2.4, "wide": 4, "who": PEOPLE},
         big=[B("FUFAJI NARAAZ!", .02, end=.24, size=135)], punch=2), [.2],
   fx=[F("ting", 0, -.1), ha(0, "mummy", "tired"), F("boing", 2, -.12), ha(2)]),
 L("naraaz", [("kid", "फूफाजी नाराज़ हो गए! मतलब, शादी पक्की!"), ("narrator", "और बारात, नाचते नाचते, सूरज की तरफ़ चल पड़ी!")],
   "Fufaji naraaz ho gaye! | Matlab, | shaadi pakki! | Aur baraat, | naachte naachte, | Suraj ki taraf | chal padi!",
   scene("space", cam("pull", 8.5, [0, 1.5, -.5]), match=True, cast=[C("kid", [.75, 1.1], "talk", face=-15), C("fufaji", [-.8, .9], "arms", face=20, angry=True)], crowd={"n": 8, "do": "bhangra", "z": -1.4, "wide": 4, "who": PEOPLE}, props=[P("sun", at=[3.4, 6.6, -30], r=2.6)]),
   [.2], fx=[ha(0, "fufaji", "angry"), F("whoosh", 1, .2), F("bell", 1, .9, .3)], beat={"1": .1}),
 L("paanch", [("boy", "बस, पाँच मिनट में पहुँच रहे हैं!"), ("kid", "भैया! सूरज से तो, रोशनी को भी, आठ मिनट लगते हैं!")],
   "Bas, | paanch minute mein | pahunch rahe hain! | Bhaiya! | Suraj se toh, | roshni ko bhi, | aath minute lagte hain!",
   scene("space", cam("front", 6.6, [0, 1.35, 0]), cast=[C("bhai", [-.75, .3], "phone", face=22, hold="phone"), C("kid", [.75, .6], "point", face=-22)], props=[P("sun", at=[2.6, 6, -26], r=3)], match=True),
   [.2], fx=[F("ting", 0, -.1), F("spark", 1, .9), ha(1, "bhai", "scared")]),
 L("saal", [("narrator", "और नाचती हुई बारात को? चौंतीस हज़ार साल!"), ("fufaji", "चौंतीस हज़ार साल?! और खाना, अभी तक नहीं लगा?!")],
   "Aur naachti hui baraat ko? | 34,000 saal! | 34,000 saal?! | Aur khaana, | abhi tak | nahi laga?!",
   scene("space", cam("front", 7, [0, 1.4, 0]), cast=[C("fufaji", [-.7, .5], "shock", face=20, then={"at": .55, "do": "talk"}), C("mummy", [.75, .4], "arms", face=-22)], match="fufaji", crowd={"n": 6, "do": "tired", "z": -2.2, "wide": 3, "who": PEOPLE[:6]}, props=[P("sun", at=[0, 7, -26], r=3.2)],
         big=[B("34,000 SAAL!", .2, end=.5, size=150)], punch=1), [.2], fx=[F("stamp", 0, 1.5), ha(1, "mummy", "tired", True)]),
 L("pluto", [("fufaji", "बस! मैं जा रहा हूँ घर!"), ("aunty", "प्लूटो को, ग्रहों की लिस्ट से निकाल दिया। वो भी, इतना नाराज़ नहीं हुआ!")],
   "Bas! | Main jaa raha hoon ghar! | Pluto ko, | grahon ki list se | nikaal diya. | Wo bhi, | itna naraaz nahi hua!",
   scene("space", cam("front", 6.8, [0, 1.4, 0]), cast=[C("fufaji", [-.78, .3], "arms", face=22, angry=True), C("dadi", [.72, .5], "talk", face=-22)], props=[P("moonball", at=[1.72, 2.25, -.7], r=.36, move="spin", speed=.4)], match=True,
         big=[B("PLUTO", .3, end=.62, size=140)], punch=1), [.2], fx=[F("steps", 0, .1, .35), F("chime", 1, -.1, .3), ha(1, "fufaji", "shocked", True)], beat={"1": .2}),
 L("garmi", [("narrator", "सूरज के पास पहुँचे, तो गर्मी ही गर्मी!"), ("mummy", "हाय राम! मेरा मेकअप!")],
   "Suraj ke paas pahunche, | toh garmi hi garmi! | Haaye Ram! | Mera makeup!",
   scene("space", cam("front", 6.6, [0, 1.4, 0]), cast=[C("mummy", [.62, .5], "shock", face=-12), C("bhai", [-.8, .3], "stand", face=22)], props=[P("sun", at=[0, 6.5, -22], r=7)], match="mummy", bg="0x3a1206", earth=False), [.2],
   fx=[F("steam", 0, .6, .3), F("boing", 1, -.1, .35), ha(1, "bhai", "doubt")]),
 L("dhaal", [("narrator", "पर नासा का एक यान, सूरज के पास सच में जाता है। कैसे? एक ढाल! आगे, लोहा पिघलाने वाली गर्मी। पीछे, कमरे जैसी ठंडक!"), ("kid", "और पीछे, बैठा कौन है?")],
   "Par NASA ka ek yaan, | Suraj ke paas | sach mein jaata hai. | Kaise? | Ek dhaal! | Aage, | loha pighlaane waali garmi. | Peechhe, | kamre jaisi thandak! | Aur peechhe, | baitha kaun hai?",
   scene("space", cam("orbit", 8, [0, 1.6, -.6]), cast=[C("kid", [1.15, 1.2], "point", face=-20)], props=[P("dhaal", at=[-.2, .05, -1.4], r=1.75), P("sun", at=[0, 6, -24], r=8)], bg="0x3a1206", earth=False,
         big=[B("AAGE: AAG", .47, end=.64, size=140), B("PEECHHE: THANDA", .65, end=.83, size=105)]), [.2], fx=[F("whoosh", 0, .3), F("land", 0, 3.4, .5), F("ting", 0, 6.2, .3)]),
 L("damaad", [("fufaji", "मैं! आख़िर, दामाद हूँ इस घर का!"), ("mummy", "दामाद?! वो तो आप, पिछली सदी में थे!")],
   "Main! | Aakhir, | damaad hoon is ghar ka! | Damaad?! | Wo toh aap, | pichhli sadi mein the!",
   scene("space", cam("front", 6.4, [0, 1.3, 0]), cast=[C("fufaji", [-.62, .25], "sitTalk", face=14, hold="cup"), C("mummy", [.85, .55], "talk", face=-25)], props=[P("chair", at=[-.62, 0, .1], face=14), P("dhaal", at=[-.3, .05, -1.7], r=1.75), P("sun", at=[0, 6, -24], r=8)], bg="0x3a1206", earth=False, match=True, punch=1),
   [.2], fx=[F("creak", 0, -.1, .3), ha(1, "fufaji", "shocked", True)], beat={"1": .25}),
 L("zameen", [("narrator", "पर असली मुसीबत? सूरज पर, ज़मीन ही नहीं है। वो तो, गरम गैस का गोला है!"), ("mummy", "तो मंडप, कहाँ लगेगा?!"), ("fufaji", "मैंने तो, पहले ही कहा था!")],
   "Par asli museebat? | Suraj par, | zameen hi nahi hai. | Wo toh, | garam gas ka gola hai! | Toh mandap, | kahaan lagega?! | Maine toh, | pehle hi kaha tha!",
   scene("space", cam("front", 6.8, [0, 1.4, 0]), cast=[C("fufaji", [-.75, .4], "arms", face=20), C("mummy", [.75, .45], "shock", face=-22, then={"at": .5, "do": "talk"})], props=[P("sun", at=[0, 5.4, -22], r=9)], bg="0x3a1206", earth=False, match="mummy", big=[B("ZAMEEN HI NAHI!", .2, end=.5, size=115)], punch=2),
   [.2], fx=[F("bubbles", 0, 2.6, .3), ha(2, "mummy", "angry")], beat={"2": .3}),
 L("end", [("kid", "अपने नाराज़ फूफाजी को, ये वीडियो भेजो!"), ("fufaji", "भेजो! पर, व्हाट्सएप पे नहीं!")],
   "Apne naraaz Fufaji ko, | ye video bhejo! | Bhejo! | Par, | WhatsApp pe nahi!",
   scene("town", cam("front", 6.6, [0, 1.35, 0]), time="dusk", cast=[C("kid", [.75, .6], "talk", face=-20), C("fufaji", [-.7, .4], "arms", face=20, angry=True)], crowd={"n": 8, "do": "bhangra", "z": -2.4, "wide": 4, "who": PEOPLE}, match="kid"), [.2],
   fx=[F("ting", 0, -.1), ha(1)], beat={"1": .1}),
]
save(NAME, "Suraj Par Shaadi... Fufaji Phir Naraaz! 😡☀️😂", """Shaadi Suraj par hai. Aur Fufaji ko card WhatsApp pe mila! 😡😂

Science: Suraj par zameen hi nahi hai, wo garam gas ka gola hai. Aur NASA ka Parker yaan Suraj ke paas sach mein gaya: uski dhaal aage se loha pighlaane jitni garam, aur peechhe kamre jaisi thandak!

Humara andaza: naachti baraat 2 ghante mein 1 km chalti hai, toh 15 crore km mein lagbhag 34,000 saal.

Apne naraaz Fufaji ko bhejo 😂👇""", ["#Baraat", "#Fufaji", "#Suraj"], [
 src("NASA: Sun facts (distance, no solid surface)", "https://science.nasa.gov/sun/facts/"),
 src("NASA: Parker Solar Probe's closest pass to the Sun (heat shield)", "https://science.nasa.gov/science-research/heliophysics/nasas-parker-solar-probe-makes-history-with-closest-pass-to-sun/"),
 src("NASA: Pluto facts (dwarf planet since 2006)", "https://science.nasa.gov/dwarf-planets/pluto/facts/")], 2, lines, first=True)
f = os.path.join(ROOT, NAME, "script.json"); d = json.load(open(f)); d["science"] = "The Sun has no ground to stand on, it is a ball of hot gas; yet NASA's Parker probe flies through its atmosphere behind a shield that is hot enough in front to melt steel while it stays as cool as a room behind."; d["outro"] = 1
d["unique"] = {"searches": ["baraat suraj tak jaaye fufaji naraaz", "बारात सूरज तक जाए तो कितने साल फूफाजी", "Indian wedding procession dancing to the Sun how long"], "closest": "Many angry-Fufaji wedding videos, none in space and none with science.", "checked": "2026-12-31"}
json.dump(d, open(f, "w"), ensure_ascii=False, indent=1)
