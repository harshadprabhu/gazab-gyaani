"""W39 told again so that somebody without any science understands it (owner, 31 December 2026: people who saw it did not know the context; it must say early that it is about wireless).
Said in words everybody knows: signal, mobile, wire. It opens with the signal, says "wireless" and "mobile" in the first scene, and shows life with a wire before the wire is gone."""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from whatif_write import *
N, D, K, U, F, V = "narrator", "dada", "kid", "uncle", "fufaji", "driver"
f = os.path.join(ROOT, "W39-dada-and-the-ghost-bell", "script.json"); d = json.load(open(f)); L = {l["id"]: l for l in d["lines"]}
def fx(what, on, plus=0, vol=.4, **k): return {"is": what, "on": on, **({"plus": plus, "vol": vol} if what not in ("laugh", "laughbig") else {"after": True}), **k}
def say(i, lines, cap, **k):
    l = L[i]; assert len(lines) <= sum(x.strip()[-1] in ".!?" for x in cap.split("|")), i
    l["say"] = [list(x) for x in lines]; l["hi"] = " ".join(t for _, t in lines); l["cap"] = cap; l.update(k)

say("hook", [(F, "मेरे पेट से, सिग्नल जाएगा?!"), (U, "जी सर! बिना तार के, आपके आर पार!"), (F, "आर पार?! अभी तो, खाना खाया है!"), (N, "ये सच में हुआ था! और इसी वायरलेस से, आज आपका मोबाइल चलता है!")],
    "Mere pet se, | signal jaayega?! | Ji sir! | Bina taar ke, | aapke aar paar! | Aar paar?! | Abhi toh, | khaana khaaya hai! | Ye sach mein | hua tha! | Aur isi wireless se, | aaj aapka mobile | chalta hai!")
L["hook"]["scene"]["big"] = [{"text": "PET SE SIGNAL?!", "at": .02, "end": .27, "size": 125}, {"text": "WIRELESS KI KAHAANI", "at": .74, "end": .99, "size": 105}]
L["taar"] = {"id": "taar", "pops": [.2], "scene": {"place": "room", "look": "home", "cam": {"shot": "front", "d": 6, "on": [0, 1.3, 0]},
    "cast": [{"as": "dada", "at": [-.75, .3], "do": "talk", "face": 20}, {"as": "kid", "at": [.8, .55], "do": "talk", "face": -25, "hold": "phone"}],
    "props": [{"is": "landline", "at": [-.2, 0, -.5], "size": .8}], "match": "kid", "big": [{"text": "TAAR KHATAM, BAAT KHATAM!", "at": .36, "end": .62, "size": 90}]}}
say("taar", [(K, "दादा! आपके टाइम पे, मोबाइल नहीं था?"), (D, "तार वाला था! बात करते करते, तार ख़त्म, तो बात ख़त्म!"), (N, "सच! एक सौ तीस साल पहले, दूर बात करनी हो, तो तार लगता था।")],
    "Dada! | Aapke time pe, | mobile nahi tha? | Taar waala tha! | Baat karte karte, | taar khatam, | toh baat khatam! | Sach! | 130 saal pehle, | door baat karni ho, | toh taar lagta tha.",
    fx=[fx("ting", 0, -.1, .35), fx("laugh", 1, react="kid", face="doubt")], beat={"1": .1})
say("bet", [(N, "फिर कोलकाता में, जगदीश चंद्र बोस ने कहा, बिना तार के, दूर की घंटी बजाऊँगा!"), *L["bet"]["say"][1:]],
    "Phir Kolkata mein, | Jagadish Chandra Bose ne kaha, | bina taar ke, | door ki ghanti bajaaunga! | " + L["bet"]["cap"].split("ghanti bajaaunga! | ", 1)[1])
say("through", [(N, "सिग्नल निकला! कोई तार नहीं! गवर्नर साहब के आर पार! दीवारों के आर पार!")], "Signal nikla! | Koi taar nahi! | Governor sahab | ke aar paar! | Deewaron ke aar paar!")
say("ring", [*L["ring"]["say"][:2], (N, "ये भूत नहीं है! ये वायरलेस है!")], L["ring"]["cap"] + " | Ye bhoot nahi hai! | Ye wireless hai!", beat={"2": .15})
for x in L["ring"]["fx"]:
    if x["is"] == "laugh": x["on"] = 2
L["ring"]["scene"]["big"] = [{"text": "TAN TAN TAN!", "at": .2, "end": .45, "size": 150}, {"text": "WIRELESS!", "at": .8, "end": .99, "size": 165}]
say("bang", [(N, "उसी सिग्नल ने, रखे हुए बारूद को भी उड़ा दिया। धड़ाम!"), L["bang"]["say"][1]], L["bang"]["cap"].replace("Usi lehar ne", "Usi signal ne"))
say("why", [(N, "राज़? रेडियो की लहर! रोशनी, दीवार से रुक जाती है। पर ये, आर पार निकल जाती है!"), (K, "जैसे मेरे फ़ोन में?"), (D, "हाँ! मोबाइल, वाई फ़ाई, सब इसी से चलते हैं! इसीलिए, बंद कमरे में भी, मम्मी का फ़ोन आ जाता है!")],
    "Raaz? | Radio ki lehar! | Roshni, | deewar se ruk jaati hai. | Par ye, | aar paar | nikal jaati hai! | Jaise mere | phone mein? | Haan! | Mobile, WiFi, | sab isi se chalte hain! | Isiliye, | band kamre mein bhi, | Mummy ka phone | aa jaata hai!",
    fx=[fx("spark", 0, 3.2, .3), fx("ting", 2, 4.2, .3, cut=1.2), fx("laugh", 2, react="kid", face="happy")])
say("nobel", [(N, "बाद में, वायरलेस के लिए नोबेल, मार्कोनी को मिला। बोस को पैसा नहीं, खोज प्यारी थी!"), *L["nobel"]["say"][1:]], L["nobel"]["cap"].replace("radio ke liye Nobel", "wireless ke liye Nobel"))
say("end", [(N, "उस दोस्त को भेजो, जो फ़ोन नहीं उठाता, और कहता है, नेटवर्क नहीं था!"), L["end"]["say"][1]], "Us dost ko bhejo, | jo phone nahi uthaata, | aur kehta hai, | network nahi tha! | " + L["end"]["cap"].split("khada ho jaata hai! | ", 1)[1])

d["lines"] = [L[i] for i in "hook taar bet dada press through ring bang why nobel end".split()]
d["about"] = ["वायरलेस", "मोबाइल"]
d["title"] = "Mere Pet Se Signal Jaayega?! 😳📡😂"
d["post"]["title"] = "Mere Pet Se Signal Jaayega?! Wireless Ki Sachchi Kahaani 😳📡😂 #shorts"
d["post"]["description"] = """Aapka mobile bina taar ke kaise chalta hai? Kahaani shuru hoti hai ek Governor sahab ke pet se! 😂📡

Sach mein hua tha: lagbhag 130 saal pehle Kolkata mein Jagadish Chandra Bose ne bina taar ke, teen deewaron ke paar, ghanti baja di. Aur signal Lieutenant Governor sahab ke bhi aar paar nikal gaya! 😲

Wajah: roshni deewar se ruk jaati hai, par radio ki lehar aar paar nikal jaati hai. Mobile aur WiFi aaj isi se chalte hain. 📱

Us dost ko bhejo jo phone nahi uthaata aur kehta hai "network nahi tha" 😂👇"""
d["post"]["hashtags"] = ["#Wireless", "#Kolkata", "#Dada", "#GazabGyani"]
json.dump(d, open(f, "w"), ensure_ascii=False, indent=1)
for n, w in (("W40-dada-the-flying-postman", ["डाक", "जहाज़"]), ("W41-dada-the-spy", ["जासूस", "नक़्शा"]), ("W42-baraat-to-the-sun", ["शादी", "सूरज"])):
    g = os.path.join(ROOT, n, "script.json"); e = json.load(open(g)); e["about"] = w; json.dump(e, open(g, "w"), ensure_ascii=False, indent=1)
