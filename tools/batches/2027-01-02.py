"""W43: what if a pressure cooker's whistle were loud enough to reach the Moon?
Mad idea: the whole colony already hears Mummy's cooker, so why not the Moon? True science: sound is a wave that needs
air (or some material) to travel; space is almost empty, so sound cannot cross it - the whistle arrives at the Moon in total silence.
The jokes are everybody's kitchen jokes (counting the seeti, the hungry Fufaji, the complaining neighbour); all lines are ours."""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from whatif_write import *
NAME = "W43-cooker-whistle-to-moon"
def F(what, on, plus=0, vol=.4, **k): return {"is": what, "on": on, **({"plus": plus, "vol": vol} if what not in ("laugh", "laughbig") else {"after": True}), **k}
def ha(on, who=None, face=None, big=False): return F("laughbig" if big else "laugh", on, **({"react": who, "face": face} if who else {}))
KIT = dict(look="kitchen")
lines = [
 L("hook", [("narrator", "अगर कुकर की सीटी, चाँद तक पहुँच जाए, तो क्या होगा?"), ("mummy", "तीन सीटी हो गईं! पूरी कॉलोनी ने सुन लीं!"), ("narrator", "पर सच तो ये है, चाँद पर कोई नहीं सुनेगा!")],
   "Agar cooker ki seeti, | chaand tak pahunch jaaye, | toh kya hoga? | Teen seeti ho gayin! | Poori colony ne sun lin! | Par sach to ye hai, | chaand par koi nahi sunega!",
   scene("room", cam("front", 6.6, [0, 1.35, 0]), **KIT, cast=[C("mummy", [.78, .4], "point", face=-20, then={"at": .78, "do": "talk"})],
         props=[P("cooker", at=[-.55, 0, -.9], size=.95, move="shake")], big=[B("CHAAND TAK SEETI?!", .05, end=.42, size=108)]), [.2],
   fx=[F("steam", 0, .2, .4), F("ting", 1, -.1), ha(1, "mummy", "smug")]),
 L("bhookh", [("fufaji", "कितनी सीटी हुईं? भूख लग रही है!"), ("kid", "चार! पूरे मोहल्ले ने गिन लीं!")],
   "Kitni seeti huin? | Bhookh lag rahi hai! | Chaar! | Poore mohalle ne gin lin!",
   scene("room", cam("front", 6.2, [0, 1.3, 0]), **KIT, match=True, cast=[C("fufaji", [-.78, .35], "talk", face=20), C("kid", [.82, .6], "talk", face=-20)]), [.2],
   fx=[F("switch", 0, .1, .3), ha(1, "fufaji", "tired")], beat={"1": .2}),
 L("rocket", [("mummy", "ये कुकर नहीं, रॉकेट है!"), ("kid", "सीटी तो सीधी ऊपर जा रही है!")],
   "Ye cooker nahi, | rocket hai! | Seeti to seedhi, | upar jaa rahi hai!",
   scene("room", cam("low", 6.0, [0, 1.5, 0]), **KIT, match=True, cast=[C("mummy", [.8, .5], "point", face=-18), C("kid", [-.8, .55], "shock", face=20)],
         props=[P("cooker", at=[0, .2, -1.0], size=1.0, move="shake")], big=[B("COOKER YA ROCKET?!", .34, end=.55, size=102)], punch=1), [.2],
   fx=[F("boing", 0, -.1, .3), F("whoosh", 1, .2, .38), ha(1, "kid", "laugh")], beat={"1": .25}),
 L("udaan", [("narrator", "सीटी उड़ी, हवा को चीरती हुई, चाँद की ओर!")],
   "Seeti udi, | hawa ko cheerti hui, | chaand ki or!",
   scene("sky", cam("low", 6.8, [0, 2.0, 0]), faces=False, props=[P("rocket", at=[-.4, -.5, 0], to=[1.2, 4.2, -3.0], done=.8, size=.6), P("moonball", at=[3.0, 4.6, -5.0], size=.8, off=True)]), [.2],
   fx=[F("motor", 0, 0, .3, cut=3.2), F("whoosh", 0, 1.4, .4)]),
 L("vigyan", [("narrator", "पर अंतरिक्ष में, हवा ही नहीं है।"), ("narrator", "आवाज़ को चलने के लिए, हवा चाहिए।"), ("narrator", "हवा नहीं, तो आवाज़ नहीं।"), ("narrator", "सीटी चाँद पर पहुँची, पर बिलकुल सन्नाटा!")],
   "Par antariksh mein, | hawa hi nahi hai. | Awaaz ko chalne ke liye, | hawa chahiye. | Hawa nahi, | to awaaz nahi. | Seeti chaand par pahunchi, | par bilkul sannata!",
   scene("moon", cam("front", 6.6, [0, 1.3, 0]), faces=False, props=[P("cooker", at=[.1, 0, -.6], size=.9, off=True), P("moonball", at=[-2.6, 3.4, -5.0], size=.7, off=True)],
         big=[B("SPACE MEIN SANNATA", .45, end=.72, size=98)]), [.25],
   fx=[F("boom", 0, .2, .32, cut=2.2)]),
 L("fayda", [("kid", "तो चाँद पर सीटी का, क्या फ़ायदा?"), ("fufaji", "वहाँ तो, पड़ोसन भी शिकायत नहीं करेगी!")],
   "To chaand par seeti ka, | kya fayda? | Wahan to, | padosan bhi | shikaayat nahi karegi!",
   scene("room", cam("front", 6.2, [0, 1.3, 0]), **KIT, match=True, cast=[C("kid", [.82, .6], "talk", face=-20), C("fufaji", [-.78, .35], "talk", face=20, then={"at": .8, "do": "arms"})], punch=1), [.2],
   fx=[F("ting", 0, -.1), ha(1, "fufaji", "smug", True)], beat={"1": .3}),
 L("padosan", [("aunty", "भाभी! आपके कुकर की आवाज़, चाँद तक जा रही है!"), ("mummy", "तो वहीं चली जाओ! वहाँ सुनाई नहीं देगा!")],
   "Bhabhi! Aapke cooker ki awaaz, | chaand tak jaa rahi hai! | To wahin chali jaao! | Wahan sunai nahi dega!",
   scene("room", cam("front", 6.2, [0, 1.3, 0]), **KIT, match=True, cast=[C("aunty", [-.8, .4], "talk", face=18), C("mummy", [.82, .5], "talk", face=-20)], punch=1), [.2],
   fx=[F("knock", 0, -.2, .35), ha(1, "aunty", "shocked", True)], beat={"1": .3}),
 L("end", [("kid", "ये उसे भेजो, जिसकी पड़ोसन हर बात की शिकायत करती है!"), ("mummy", "पर गैस बंद करना, मत भूलना!")],
   "Ye use bhejo, | jiski padosan, | har baat ki shikaayat karti hai! | Par gas band karna, | mat bhoolna!",
   scene("room", cam("front", 6.0, [0, 1.3, 0]), **KIT, match=True, cast=[C("kid", [.78, .6], "talk", face=-18), C("mummy", [-.78, .45], "talk", face=16)]), [.2],
   fx=[F("ting", 0, -.1), ha(1, "mummy", "happy")], beat={"1": .15}),
]
save(NAME, "Agar Cooker Ki Seeti Chaand Tak Pahunch Jaaye Toh?! 🚀🍲😂", """Mummy ki cooker ki seeti itni tez ki poori colony sun le... par kya wo chaand tak jaayegi? 🍲🌕

Sach: awaaz ek wave hai jise chalne ke liye hawa (ya koi cheez) chahiye. Space lagbhag khaali hai, isliye awaaz wahan chal hi nahi sakti. Seeti chaand tak "pahunche" bhi, to wahan bilkul sannata! 🤫🚀

Isi liye space mein astronaut aapas mein radio se baat karte hain, awaaz se nahi.

Ye us dost ko bhejo jiski padosan har baat ki shikaayat karti hai 😂👇""", ["#Cooker", "#Space", "#Chaand"], [
 src("Smithsonian National Air and Space Museum: how does sound travel through space?", "https://howthingsfly.si.edu/ask-an-explainer/how-does-sound-travel-through-space"),
 src("The Conversation: why isn't there any sound in space - an astronomer explains", "https://theconversation.com/why-isnt-there-any-sound-in-space-an-astronomer-explains-why-in-space-no-one-can-hear-you-scream-217885"),
 src("ScienceABC: how does a pressure cooker work (the whistle)", "https://www.scienceabc.com/innovation/pressure-cooker-work.html")], 2, lines, style="whatif")
f = os.path.join(ROOT, NAME, "script.json"); d = json.load(open(f)); d["about"] = ["कुकर", "चाँद"]; d["outro"] = 1
d["science"] = "Sound is a wave that needs a material such as air to travel through; space is almost empty (near-vacuum), so sound cannot travel in it - a whistle reaching the Moon would be completely silent, which is why astronauts talk to each other by radio, not voice."
d["unique"] = {"searches": ["agar cooker ki seeti chaand tak pahunch jaaye funny space silent no sound", "कुकर की सीटी चाँद तक अंतरिक्ष में आवाज़ नहीं funny reel", "pressure cooker whistle moon no sound in space vacuum comedy animation hindi"],
 "closest": "Many clips state 'no sound in space' as a plain fact. Nobody builds it as an Indian kitchen comedy - the colony that hears every cooker, the hungry Fufaji counting seeti, and the neighbour who can finally be escaped on the Moon. All lines and scenes are ours.", "checked": "2027-01-02"}
json.dump(d, open(f, "w"), ensure_ascii=False, indent=1)
