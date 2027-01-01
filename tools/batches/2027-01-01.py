"""W40 written again after RECIPE.md: what if your parcel flew straight to jail? It did once: the first official airmail (1911) landed beside Naini jail.
The jokes are everybody's delivery jokes (the OTP, "bas do minute", the neighbour who takes the parcel, the electricity bill); the lines are ours."""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from whatif_write import *
NAME = "W40-dada-the-flying-postman"
def F(what, on, plus=0, vol=.4, **k): return {"is": what, "on": on, **({"plus": plus, "vol": vol} if what not in ("laugh", "laughbig") else {"after": True}), **k}
def ha(on, who=None, face=None, big=False): return F("laughbig" if big else "laugh", on, **({"react": who, "face": face} if who else {}))
COP = dict(voice="driver")
lines = [
 L("hook", [("narrator", "अगर आपका पार्सल, उड़कर सीधे जेल पहुँच जाए, तो क्या होगा?"), ("driver", "हाथ ऊपर! ओटीपी बताओ!"), ("narrator", "सच में हुआ था! दुनिया की पहली सरकारी हवाई डाक, उतरी जेल के पास!")],
   "Agar aapka parcel, | udkar seedhe jail | pahunch jaaye, | toh kya hoga? | Haath upar! | OTP bataao! | Sach mein hua tha! | Duniya ki pehli | sarkaari hawaai daak, | utri | jail ke paas!",
   scene("mela", cam("front", 7.4, [0, 1.5, 0]), cast=[C("cop", [.72, .2], "point", face=-20, angry=True, **COP), C("dada", [-.72, .4], "shock", face=20)],
         props=[P("jail", at=[0, 0, -4.4], text="JAIL", size=.85), P("biplane", at=[-3.4, 3.75, -4.6], to=[7.5, 3.5, -4.6], done=.75, size=.34), P("dabba", at=[0, 0, -.95], size=1.25, move="fall", when=.07), P("chitthi", at=[0, 0, -.2], size=.5, n=60)],
         big=[B("PARCEL, JAIL MEIN?!", .03, end=.38, size=115)]), [.2],
   fx=[F("motor", 0, 0, .22, cut=3), F("land", 0, 1, .45), F("boing", 1, -.1), ha(1, "dada", "scared"), F("stamp", 2, .2)]),
 L("pehle", [("dada", "हमारे ज़माने में, ट्रैकिंग नहीं थी! बस, डाकिया था!"), ("kid", "और पता ग़लत हो, तो?"), ("dada", "तो चिट्ठी, पड़ोसी पढ़ता था!")],
   "Hamaare zamaane mein, | tracking nahi thi! | Bas, | daakiya tha! | Aur pata galat ho, toh? | Toh chitthi, | padosi padhta tha!",
   scene("room", cam("front", 6.2, [0, 1.3, 0]), look="home", match="dada", cast=[C("dada", [-.75, .4], "talk", face=18), C("kid", [.8, .6], "talk", face=-20, hold="phone")]), [.2],
   fx=[F("page", 0, .2), F("ting", 1, -.1), ha(2, "kid", "shocked")], beat={"2": .15}),
 L("chitthi", [("narrator", "फिर उन्नीस सौ ग्यारह में, आया हवाई जहाज़! और, साढ़े छह हज़ार चिट्ठियाँ!"), ("mummy", "ये मेरी सास को देना!"), ("dada", "जवाब भी लाऊँ?"), ("mummy", "जवाब तो वो, रोज़ देती हैं!")],
   "Phir 1911 mein, | aaya | hawaai jahaz! | Aur, | saadhe chhe hazaar | chitthiyan! | Ye meri saas ko dena! | Jawaab bhi laaun? | Jawaab toh wo, | roz deti hain!",
   scene("mela", cam("front", 6.4, [0, 1.35, 0]), match="dada", cast=[C("mummy", [.8, .3], "give", face=-18, then={"at": .8, "do": "talk"}), C("dada", [-.8, .4], "stand", face=22)],
         props=[P("biplane", at=[0, 0, -4.8], size=.9, off=True), P("chitthi", at=[0, 0, -.5], size=.55, bag=True, high=1.2)], big=[B("6,500 CHITTHIYAN", .3, end=.56, size=120)], punch=3), [.2],
   fx=[F("motor", 0, .3, .2, cut=2.6), F("paper", 0, 3.2, .45), ha(3, "dada", "shocked")], beat={"3": .25}),
 L("udaan", [("narrator", "प्रयागराज से उड़ा, यमुना के ऊपर!"), ("dada", "बस, दो मिनट में पहुँच रहा हूँ!")],
   "Prayagraj se uda, | Yamuna ke upar! | Bas, | do minute mein | pahunch raha hoon!",
   scene("sky", cam("low", 6.6, [0, 1.9, 0]), faces=False, cast=[C("dada", [0, .98, .5], "sit", size=.85)], props=[P("biplane", at=[0, 0, 0], size=1)]), [.2],
   fx=[F("motor", 0, 0, .34, cut=3.6), ha(1)]),
 L("pankha", [("kid", "झूठ! तेरह मिनट लगे थे! पर जहाज़, ऊपर टिका कैसे?"), ("narrator", "पंख, हवा को नीचे धकेलते हैं। और हवा, जहाज़ को ऊपर!"), ("kid", "पंखा भी यही करता है! वो क्यों नहीं उड़ता?"), ("dada", "उसे बिजली के बिल ने, दबा रखा है!")],
   "Jhooth! | Terah minute lage the! | Par jahaz, | upar tika kaise? | Pankh, hawa ko | neeche dhakelte hain. | Aur hawa, | jahaz ko upar! | Pankha bhi yahi karta hai! | Wo kyun nahi udta? | Use bijli ke bill ne, | daba rakha hai!",
   scene("room", cam("front", 6.0, [0, 1.35, 0]), look="home", match="dada", cast=[C("kid", [.75, .55], "talk", face=-18), C("dada", [-.8, .35], "stand", face=14, then={"at": .79, "do": "talk"})],
         props=[P("fan", at=[1.15, 2.3, -1.7], size=.55), P("biplane", at=[-.62, 2.05, -1.1], size=.17, move="bob")], big=[B("HAWA NEECHE, JAHAZ UPAR", .34, end=.53, size=100)], punch=3), [.2],
   fx=[F("boing", 0, -.1, .3), F("whoosh", 1, .2, .35), ha(3, "kid", "laugh", True)], beat={"3": .3}),
 L("jail", [("driver", "यहाँ से लोग, भागते हैं! तुम उड़कर, आए हो?!"), ("dada", "साहब! साइन कर दो!"), ("driver", "पहले, ओटीपी!")],
   "Yahan se log, | bhaagte hain! | Tum udkar, | aaye ho?! | Sahab! | Sign kar do! | Pehle, | OTP!",
   scene("mela", cam("front", 6.4, [0, 1.35, 0]), match=True, cast=[C("cop", [.75, .3], "talk", face=-20, **COP), C("dada", [-.8, .45], "give", face=20)],
         props=[P("jail", at=[2.5, 0, -4.6], text="NAINI JAIL", size=.85), P("dabba", at=[-.05, 0, -.9], size=1.1)], punch=2), [.2],
   fx=[F("land", 0, -.2, .5), F("paper", 1, .1, .35), ha(2, "dada", "tired")], beat={"2": .3}),
 L("end", [("kid", "उसे भेजो, जिसका पार्सल, पड़ोसी लेता है!"), ("dada", "पर ओटीपी, किसी को मत बताना!")],
   "Use bhejo, | jiska parcel, | padosi leta hai! | Par OTP, | kisi ko mat bataana!",
   scene("room", cam("front", 6.0, [0, 1.3, 0]), look="home", cast=[C("kid", [.75, .6], "talk", face=-18), C("dada", [-.75, .4], "stand", face=14, then={"at": .5, "do": "talk"})]), [.2],
   fx=[F("ting", 0, -.1), ha(1)], beat={"1": .15}),
]
save(NAME, "Agar Parcel Udkar Jail Pahunch Jaaye Toh?! ✈️📦😂", """Aapka parcel udkar seedhe jail pahunch jaaye, toh kya hoga? OTP bataao! 😂📦

Sach mein hua tha: duniya ki pehli sarkaari hawaai daak 18 February 1911 ko Prayagraj se udi. 6,500 chitthiyan, 13 minute, aur jahaz utra Naini mein, jail ke paas! ✈️😲

Wajah: pankh hawa ko neeche dhakelte hain, toh hawa jahaz ko upar dhakelti hai.

Us dost ko bhejo jiska parcel hamesha padosi leta hai 😂👇""", ["#Parcel", "#Prayagraj", "#Dada"], [
 src("Guinness World Records: first airmail flight", "https://www.guinnessworldrecords.com/world-records/106718-first-airmail-flight"),
 src("Ministry of Communications, Government of India (PIB): first airmail, landing near the Central Jail", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2104087"),
 src("NASA Glenn Research Center: lift from flow turning", "https://www.grc.nasa.gov/www/k-12/VirtualAero/BottleRocket/airplane/right2.html")], 1, lines, style="true", first=True)
f = os.path.join(ROOT, NAME, "script.json"); d = json.load(open(f)); d["series"] = "Dada ke kisse"; d["about"] = ["पार्सल", "डाक"]; d["outro"] = 0
d["science"] = "A wing pushes air down, so the air pushes the wing up; the first official airmail flew that way on 18 February 1911 from Prayagraj to Naini: 6,500 letters, 13 minutes, landing near the Central Jail."
d["unique"] = {"searches": ["agar parcel jail pahunch jaaye OTP funny pehli hawai daak 1911", "दुनिया की पहली हवाई डाक 1911 इलाहाबाद नैनी", "first airmail 1911 Allahabad Naini Pequet funny animation"],
 "closest": "Many short clips tell the fact seriously. Nobody tells it as a delivery comedy (the OTP at the jail gate, the neighbour, the fan and the electricity bill); all lines and scenes are ours. The owner asked for known history.", "checked": "2027-01-01"}
json.dump(d, open(f, "w"), ensure_ascii=False, indent=1)
