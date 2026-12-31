"""The four short endings ("follow aur subscribe") that video/engine3d/handles.sh puts behind every 3D video.
Each platform has its own four, with only its own button. After a change, for each of youtube, instagram, facebook: python3 tools/batches/outro.py PLATFORM,
video/engine3d/make3d.sh video/outro OUT, then tools/cut_outro.sh OUT.mp4 BOUNDS.json PLATFORM."""
import json, sys; sys.path.insert(0, "tools")
from whatif_write import *
R = lambda who, x=0, do="point", **k: {**scene("room", cam("push", 7.6, [0, 1.85, 0]), cast=[C(who, [x, .3], do, **k)]), "gaze": -.02}  # gaze: the speaker sits lower, below the buttons
lines = [
  L("fufaji", [("fufaji", "फ़ॉलो और सब्सक्राइब नहीं किया? मैं नाराज़ हूँ!")], "Follow aur subscribe nahi kiya? | Main naraaz hoon!", {**R("fufaji", do="arms", angry=True), "look": "home"}, [0.2], after=.75),
  L("mummy", [("mummy", "फ़ॉलो और सब्सक्राइब कर लो! वरना बिस्कुट नहीं मिलेगा!")], "Follow aur subscribe kar lo! | Warna biscuit nahi milega!", {**R("mummy", hold="biscuit"), "look": "kitchen"}, [0.2], after=.75),
  L("kid", [("kid", "और कहानियाँ चाहिए? जल्दी से फ़ॉलो और सब्सक्राइब करो!")], "Aur kahaniyan chahiye? | Jaldi se follow aur subscribe karo!", {**R("kid", do="cheer"), "look": "bedroom"}, [0.2], after=.75),
  L("dadi", [("aunty", "बेटा, फ़ॉलो और सब्सक्राइब करके ही जाना!")], "Beta, follow aur subscribe | karke hi jaana!", {**R("dadi", do="show"), "look": "home"}, [0.2], after=.75),
]
post = {"title": "ending", "description": "ending", "hashtags": []}
os.makedirs("video/outro", exist_ok=True)
only = {"youtube": "yt", "instagram": "ig", "facebook": "fb"}[(sys.argv[1:] or ["youtube"])[0]]
json.dump({"kind": "whatif", "only": only, "style": "outro", "lang": "hi", "voice": {"engine": "fun", "gap_ms": 200}, "music": {"tune": 2}, "title": "ending", "post": post, "post_hi": post, "lines": lines}, open("video/outro/script.json", "w"), ensure_ascii=False, indent=1)
