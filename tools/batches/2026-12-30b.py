import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from whatif_write import *
import json
M = dict(mars=True)
def TABLE(z=.75, **k): return P("aam", at=[0, .92, z], high=.92, size=.5, **k)  # the slices on a table, so they stay in the picture with the face
N = "W34-dadi-pickle-on-mars"
save(N, "Dadi Ne Mars Par Aam Sukhaye, Ubla Bhi Aur Jama Bhi! 🥭🪐",
 "Science fact: Mars ki hawa itni patli hai ki wahan paani ek saath ubal bhi sakta hai aur jam bhi sakta hai! 🤯 Dadi achaar banane pahunchi, aur wahan ki mitti ne sab bigaad diya. 😂\n\nAapke ghar mein achaar chor kaun hai? 👇",
 ["#Achaar", "#Mars", "#Dadi"], [
 src("Exploratorium: on Mars, water can boil and freeze at the same time", "https://www.exploratorium.edu/snacks/boyle-ing-water"),
 src("NASA Mars Fact Sheet: air pressure", "https://nssdc.gsfc.nasa.gov/planetary/factsheet/marsfact.html"),
 src("NASA Spinoff: freeze-dried food", "https://spinoff.nasa.gov/Spinoff2020/cg_2.html"),
 src("NASA Science: Phoenix found perchlorate in the soil of Mars", "https://science.nasa.gov/mission/mars-phoenix/"),
 src("Space.com: why that salt is toxic for people", "https://www.space.com/21554-mars-toxic-perchlorate-chemicals.html")], 4, [
 L("hook", [("narrator", "दादी ने मार्स पर आम सुखाए। आम उबल भी रहा है, और जम भी रहा है!"), ("aunty", "ये कैसा चूल्हा है?!")], "Dadi ne Mars par aam sukhaye. | Aam ubal bhi raha hai, | aur jam bhi raha hai! | Ye kaisa chulha hai?!",
   scene("moon", cam("push", 4.9, [0, 1.25, 0]), **M, gaze=-.5, cast=[C("dadi", [-.2, -.4], "shock")], props=[TABLE(.35, boil=True, frost=True)], big=[B("UBAL + JAM?!", .08, size=150, end=.66)]), [.2]),
 L("thief", [("aunty", "हर साल, मेरा अचार ग़ायब! इस बार वहाँ बनाऊँगी, जहाँ कोई चोर ना हो!")], "Har saal, | mera achaar gaayab! | Is baar wahan banaungi, | jahan koi chor na ho!",
   scene("room", cam("front", 7.2, [0, 1.3, 0]), look="kitchen", match=True, cast=[C("dadi", [-.5, .5], "talk", face=15, angry=True), C("dada", [-.42, -1.75], "eat", hold="jar", face=15)])),
 L("mars", [("narrator", "और दादी पहुँच गईं मार्स!"), ("aunty", "बारिश ज़ीरो। पड़ोसी ज़ीरो। चोर भी ज़ीरो!")], "Aur Dadi pahunch gayin Mars! | Baarish zero. | Padosi zero. | Chor bhi zero!",
   scene("moon", cam("front", 7.5, [0, 1.4, 0]), **M, match="dadi", cast=[C("dadi", [-.4, .3], "talk", then={"at": .55, "do": "cheer"})], props=[P("rocket", at=[1.5, 0, -3], size=.8), P("jar", at=[.75, .02, .1], size=.5)], big=[B("CHOR: ZERO", .75, size=150)])),
 L("boil", [("narrator", "पर आम रखते ही, वो उबलने लगा!"), ("aunty", "अरे! मैंने गैस तो जलाई ही नहीं!")], "Par aam rakhte hi, | wo ubalne laga! | Arre! | Maine gas toh jalaayi hi nahi!",
   scene("moon", cam("push", 4.9, [0, 1.2, 0]), **M, gaze=-.62, cast=[C("dadi", [-.1, -.5], "look", then={"at": .45, "do": "shock"})], props=[TABLE(.25, boil=True)])),
 L("freeze", [("narrator", "और अगले ही पल, जम भी गया!"), ("aunty", "उबलना है, या जमना है? एक फ़ैसला कर!")], "Aur agle hi pal, | jam bhi gaya! | Ubalna hai, | ya jamna hai? | Ek faisla kar!",
   scene("moon", cam("front", 4.6, [0, 1.2, 0]), **M, gaze=-.62, cast=[C("dadi", [0, -.5], "point", angry=True)], props=[TABLE(.25, boil=True, frost=True)])),
 L("science", [("kid", "दादी, मार्स की हवा बहुत पतली है! यहाँ पानी, एक साथ उबल भी सकता है, और जम भी सकता है!"), ("aunty", "एक साथ?!")], "Dadi, | Mars ki hawa bahut patli hai! | Yahan paani, | ek saath ubal bhi sakta hai, | aur jam bhi sakta hai! | Ek saath?!",
   scene("moon", cam("front", 7.4, [0, 1.35, 0]), **M, gaze=-.36, cast=[C("kid", [.85, .2], "show", face=-25), C("dadi", [-.9, .1], "look", face=30, then={"at": .82, "do": "shock"})], props=[TABLE(1.0, boil=True, frost=True)], big=[B("PATLI HAWA", .15, size=150)]), [.4]),
 L("dry", [("narrator", "फिर बर्फ़ भी, भाप बनकर उड़ गई। और आम सूख गया!"), ("aunty", "ना धूप, ना गैस! वाह रे मार्स!")], "Phir baraf bhi, | bhaap bankar ud gayi. | Aur aam sookh gaya! | Na dhoop, na gas! | Waah re Mars!",
   scene("moon", cam("front", 5, [0, 1.3, 0]), **M, gaze=-.62, cast=[C("dadi", [0, -.5], "clap", then={"at": .6, "do": "bhangra"})], props=[TABLE(.25, dry=True)], confetti=True)),
 L("astro", [("narrator", "इसे कहते हैं फ़्रीज़ ड्राइंग। एस्ट्रोनॉट का खाना भी, ऐसे सुखाते हैं!"), ("aunty", "मतलब, नासा ने मेरी रेसिपी चुराई!")], "Ise kehte hain freeze drying. | Astronaut ka khaana bhi, | aise sukhaate hain! | Matlab, | NASA ne meri recipe churaayi!",
   scene("space", cam("front", 6.2, [0, 1.7, 0]), road=False, cast=[C("dadi", [-.3, .4], "talk", face=10, move="bob", then={"at": .6, "do": "arms"})], props=[P("iss", at=[.9, 2.9, -3], size=.8), P("jar", at=[.9, 1.0, .9], size=.6, move="bob"), P("tiffin", at=[-1.25, 1.5, .4], size=.5, move="bob")])),
 L("dust", [("narrator", "दादी अचार चखने ही वाली थीं, कि आई धूल की आँधी!"), ("kid", "दादी, रुको! इसे मत खाना!")], "Dadi achaar chakhne hi waali thin, | ki aayi dhool ki aandhi! | Dadi, ruko! | Ise mat khaana!",
   scene("moon", cam("push", 5.6, [0, 1.3, 0]), **M, cast=[C("dadi", [-.7, .3], "show", hold="jar", face=25, then={"at": .5, "do": "shock"}), C("kid", [1.6, -1.4], "run", face=-40, to=[.75, 0, .1], done=.62)], props=[P("dhool", at=[0, .1, .6])], shake=True, big=[B("RUKO!", .62)])),
 L("salt", [("kid", "इस मिट्टी में, ज़हरीला नमक है!"), ("aunty", "नमक? वो तो अचार में मैं भी डालती हूँ!"), ("kid", "ये वाला नहीं, दादी!")], "Is mitti mein, | zehreela namak hai! | Namak? | Wo toh achaar mein | main bhi daalti hoon! | Ye waala nahi, Dadi!",
   scene("moon", cam("front", 7.2, [0, 1.4, 0]), **M, cast=[C("kid", [.8, .2], "point", face=-30, then={"at": .75, "do": "no"}), C("dadi", [-.8, .2], "arms", face=30)])),
 L("fact", "ये सच है! नासा के यान फ़ीनिक्स को, मार्स की मिट्टी में, यही नमक मिला था।", "Ye sach hai! | NASA ke yaan Phoenix ko, | Mars ki mitti mein, | yahi namak mila tha.",
   scene("moon", cam("pull", 8, [0, 1.3, 0]), **M, props=[P("lander", at=[-.1, .02, 0], face=25, size=1.15)], notes=["Perchlorate: Phoenix lander, 2008"])),
 L("home", [("narrator", "दादी ख़ाली हाथ घर लौटीं। और अचार चोर, रंगे हाथ पकड़ा गया!"), ("aunty", "आप?!"), ("dada", "मैं तो बस, नमक चेक कर रहा था!")], "Dadi khaali haath ghar lautin. | Aur achaar chor, | range haath pakda gaya! | Aap?! | Main toh bas, | namak check kar raha tha!",
   scene("room", cam("front", 7.2, [0, 1.3, 0]), look="kitchen", cast=[C("dada", [.8, .4], "eat", hold="jar", face=-20, then={"at": .66, "do": "shock"}), C("dadi", [-.95, .1], "shock", face=35, then={"at": .7, "do": "arms"}, angry=True)], big=[B("ACHAAR CHOR!", .4, size=150)], shake=True)),
 L("end", "आपके घर में, अचार चोर कौन है? उसे ये वीडियो भेजो!", "Aapke ghar mein, | achaar chor kaun hai? | Use ye video bhejo!",
   scene("room", cam("push", 7.2, [0, 1.3, 0]), look="kitchen", match="dada", cast=[C("dada", [.3, .5], "run", hold="jar", face=-60, to=[-.9, 0, .5]), C("dadi", [1.4, -.1], "run", face=-60, angry=True, to=[.5, 0, -.1])])),
])
p = os.path.join(ROOT, N, "script.json"); d = json.load(open(p))
d["science"] = "The air of Mars is so thin that water there can boil and freeze at the same time; the ice then turns straight into vapour (freeze drying). Its soil holds a toxic salt, perchlorate."
d["unique"] = {"searches": ["dadi mars par aam ka achaar sukhaye ubla bhi jama bhi", "दादी मंगल ग्रह पर अचार बनाने गई", "grandma makes mango pickle on Mars funny animation water boils and freezes"], "closest": "A 31 s Short 'Chaand par Dadi ka achaar' (the Moon) and a 17 s magic story of a grandmother bringing red soil from Mars; neither has the boiling and freezing, the salt or the pickle thief.", "checked": "2026-12-30"}
d["hold"] = True; d["outro"] = 2
json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
