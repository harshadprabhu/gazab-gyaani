"""Helpers for writing queue scripts. usage: from mk import *; save(folder, script)"""
import json, os
Q = os.path.join(os.path.dirname(__file__), "..", "queue")
VOICE = {"sid": 6, "speed": 1.0, "gap_ms": 450, "max_inner_gap": 0.3}
END_HI = "ऐसे ही गज़ब और सच्चे फ़ैक्ट्स के लिए, गज़ब ज्ञानी को फ़ॉलो करना मत भूलिए!"
END_CAP = ["For more amazing true facts,", "follow GAZAB GYAANI!"]
P = "https://www.pexels.com/video/"
def clip(q=None, cid=None, **k):
    d = {"type": "clip"}
    if cid: d["clip"] = cid
    if q: d["clip_query"] = q
    d.setdefault("zoom", [1.0, 1.1]); d.update(k); return d
def num(value, top, label, q=None, cid=None, **k):
    d = {"type": "number", "value": value, "top": top, "label": label, "y": 700, "clip_dim": 0.45}
    if isinstance(value, int): d["count_secs"] = 1.3
    if cid: d["clip"] = cid
    if q: d["clip_query"] = q
    d.update(k); return d
def txt(lines, q=None, cid=None, y=540, **k):
    d = {"type": "text", "y": y, "clip_dim": 0.35,
         "lines": [dict(text=a, size=b, color=c, at=at, **({"dy": dy} if dy is not None else {})) for a, b, c, at, dy in lines]}
    if cid: d["clip"] = cid
    if q: d["clip_query"] = q
    d.update(k); return d
def end(q=None, cid=None):
    d = {"type": "end"}
    if cid: d["clip"] = cid
    if q: d["clip_query"] = q
    return d
def save(folder, slug, topic, theme, sources, lines, cover, post, clips=()):
    s = {"slug": slug, "topic": topic, "voice": VOICE, "style": "real-clips", "caption_y": 1600,
         "theme": dict(zip(["bg_top", "bg_bottom", "accent", "accent2"], theme)),
         "credit_line": "Videos: free stock clips (free license)", "images": [],
         "clips": [{"id": i, "source": "pexels", "url": P + u} for i, u in clips],
         "sources": [{"name": n, "url": u} for n, u in sources],
         "lines": [{"hi": h, "cap": c, "scene": sc} for h, c, sc in lines] + [{"hi": END_HI, "cap": END_CAP, "scene": cover.pop("end_scene")}],
         "cover": cover, "post": post}
    os.makedirs(os.path.join(Q, folder), exist_ok=True)
    json.dump(s, open(os.path.join(Q, folder, "script.json"), "w"), ensure_ascii=False, indent=1)
    return s
