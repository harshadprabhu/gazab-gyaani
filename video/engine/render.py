# Generic Gazab Gyaani renderer: Shorts at 1080x1920, or long widescreen videos at 1920x1080 (30 fps).
# usage: render.py script.json images_dir fonts_dir bounds.json out.mp4 [preview_times|cover.jpg]
# env: TOTAL (seconds), VOICE_DELAY, F0/F1 (frame range for parallel parts)
import json, math, os, subprocess, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import characters as CH

SCRIPT, IMGDIR, FONTS, BOUNDS, OUT = sys.argv[1:6]
EXTRA = sys.argv[6] if len(sys.argv) > 6 else None
S = json.load(open(SCRIPT))
# Widescreen ("landscape") videos keep the same layout numbers (made for a 1920-tall frame):
# they are drawn on a wide 3412x1920 canvas and scaled down to 1920x1080 when encoded.
LANDSCAPE = S.get("format") == "landscape"
W, H, FPS = (3412, 1920, 30) if LANDSCAPE else (1080, 1920, 30)
OUT_W, OUT_H = (1920, 1080) if LANDSCAPE else (W, H)
LINES = S["lines"]
DELAY = float(os.environ.get("VOICE_DELAY", "0.3"))
VB = [[a + DELAY, b + DELAY] for a, b in json.load(open(BOUNDS))]
TOTAL = float(os.environ.get("TOTAL", VB[-1][1] + 1.2))
STARTS = [0.0] + [VB[k][0] - 0.12 for k in range(1, len(VB))] + [TOTAL]

TH = S.get("theme", {})
BG1 = tuple(TH.get("bg_top", [6, 22, 40])); BG2 = tuple(TH.get("bg_bottom", [2, 6, 14]))
ACC = tuple(TH.get("accent", [255, 196, 64])); ACC2 = tuple(TH.get("accent2", [90, 170, 255]))
WHITE = (255, 255, 255)
COL = {"accent": ACC, "accent2": ACC2, "white": WHITE, "red": (235, 70, 60), "blue": (70, 150, 255),
       "green": (90, 210, 120), "grey": (170, 175, 185)}
def col(c, d=WHITE):
    if c is None: return d
    return tuple(c) if isinstance(c, list) else COL.get(c, d)

def F(name, sz): return ImageFont.truetype(f"{FONTS}/{name}", sz)
F_CAP = F("Poppins-ExtraBold.ttf", 92 if LANDSCAPE else 62)
F_NUM = F("Anton.ttf", 330)
F_TITLE = F("Anton.ttf", 150)
F_BIG = F("Anton.ttf", 120)
F_SUB = F("Poppins-SemiBold.ttf", 52)
F_SMALL = F("Poppins-Medium.ttf", 32)
F_TINY = F("Poppins-Medium.ttf", 26)
F_DEV = F("Baloo2.ttf", 46)

def ease(p): p = min(1, max(0, p)); return p * p * (3 - 2 * p)
def eout(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3
def back(p, k=1.9):  # ease-out with overshoot: goes a little past 1, then settles
    p = min(1, max(0, p)); q = p - 1; return 1 + (k + 1) * q ** 3 + k * q ** 2
ANIM = S.get("animation", "lively") != "calm"

# ---------- images ----------
def autotrim(im):
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    m = a.max(2)
    colmask = (m.std(0) > 6) | (m.mean(0) > 35); rowmask = (m.std(1) > 6) | (m.mean(1) > 35)
    xs, ys = np.where(colmask)[0], np.where(rowmask)[0]
    if len(xs) and len(ys): im = im.crop((xs[0], ys[0], xs[-1] + 1, ys[-1] + 1))
    return im
IMG = {}
for spec in S.get("images", []):
    im = autotrim(Image.open(os.path.join(IMGDIR, spec["file"])).convert("RGB"))
    if spec.get("crop"): im = im.crop(tuple(spec["crop"]))
    rgba = im.convert("RGBA")
    if spec.get("white_background"):
        a = np.asarray(im).astype(np.float32); d = 255 - a.min(2)
        al = np.clip((d - 10) * 7, 0, 255).astype(np.uint8)
        rgba.putalpha(Image.fromarray(al).filter(ImageFilter.GaussianBlur(1.0)))
    if spec.get("frame"):  # vintage plate shown as a card with rounded corners and a soft shadow
        tw = int(W * spec.get("frame_width", 0.82)); th = int(im.height * tw / im.width)
        card = im.resize((tw, th), Image.LANCZOS).convert("RGBA")
        m = Image.new("L", (tw, th), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, tw - 1, th - 1), 36, fill=255); card.putalpha(m)
        pad = 60; sh = Image.new("RGBA", (tw + 2 * pad, th + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 14, pad + tw, pad + th + 14), 36, fill=(0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(22)); sh.alpha_composite(card, (pad, pad))
        rgba = sh
    IMG[spec["file"]] = {"rgb": im, "rgba": rgba, "cut": bool(spec.get("white_background") or spec.get("frame"))}

# ---------- background: theme gradient + drifting soft particles ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
g = (yy / H)[..., None]
GRAD = Image.fromarray((np.array(BG1) * (1 - g) + np.array(BG2) * g).astype(np.uint8)).convert("RGBA")
VIGNETTE = np.clip(1.35 - (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2), 0.65, 1)[..., None]
GRAIN = [np.random.default_rng(i).normal(0, 6.0, (H // 2, W // 2)).astype(np.float32) for i in range(8)]
rng = random.Random(11)
PARTS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 9), rng.uniform(15, 60), rng.uniform(0, 6.28)) for _ in range(70)]
RW, RH = W // 4, H // 4
def rays(gt):
    """slowly turning soft light rays from above, drawn small and scaled up"""
    lay = Image.new("RGBA", (RW, RH), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cx, cy = RW / 2, -RH * 0.15; n = 9
    for i in range(n):
        a = math.radians(i * 360 / n + gt * 6); w = math.radians(9)
        L = RH * 1.6
        d.polygon([(cx, cy), (cx + L * math.cos(a - w), cy + L * math.sin(a - w)), (cx + L * math.cos(a + w), cy + L * math.sin(a + w))],
                  fill=ACC + (16,))
    return lay.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
def background(gt):
    c = GRAD.copy()
    if ANIM: c.alpha_composite(rays(gt))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, r, sp, ph in PARTS:
        yy_ = (y - gt * sp) % (H + 40) - 20; xx_ = x + 18 * math.sin(gt * 0.6 + ph)
        d.ellipse((xx_ - r, yy_ - r, xx_ + r, yy_ + r), outline=(255, 255, 255, 60), width=2, fill=(255, 255, 255, 14))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
    return c

def cover(img, t, z0, z1, fx=0.5, fy=0.5):
    z = z0 + (z1 - z0) * ease(t); iw, ih = img.size
    s = max(W / iw, H / ih) * z; cw, ch = W / s, H / s
    cx = min(max(fx * iw, cw / 2), iw - cw / 2) if cw < iw else iw / 2
    cy = min(max(fy * ih, ch / 2), ih - ch / 2) if ch < ih else ih / 2
    return img.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BICUBIC)

def place(canvas, img, cx, cy, scale, rot=0, alpha=1.0):
    w, h = img.size
    im = img.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

def text(d, xy, s, f, fill=WHITE, anchor="mm"):
    d.text((xy[0] + 3, xy[1] + 5), s, font=f, fill=(0, 0, 0, 150), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=2, stroke_fill=(0, 0, 0, 120))

def fit(s, f, maxw):
    while f.getlength(s) > maxw and f.size > 40: f = f.font_variant(size=int(f.size * 0.92))
    return f

_TXT = {}
def text_img(s, f, fill):
    key = (s, f.path, f.size, fill)
    if key not in _TXT:
        l, t_, r, b = f.getbbox(s, anchor="mm"); pad = 24
        im = Image.new("RGBA", (r - l + 2 * pad, b - t_ + 2 * pad), (0, 0, 0, 0))
        text(ImageDraw.Draw(im), (im.width / 2, im.height / 2), s, f, fill)
        _TXT[key] = im
    return _TXT[key]
def stext(canvas, s, f, cx, cy, p, fill=WHITE, rise=40, pop=None):
    if p <= 0: return
    f = fit(s, f, W - 90)
    if pop is None: pop = ANIM and f.size >= 90
    if not pop:
        im = text_img(s, f, fill)
        if p < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * eout(p))))
        canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy + rise * (1 - eout(p)) - im.height / 2)))
        return
    # pop in: grows past full size, settles, then breathes a little
    sc = 0.35 + 0.65 * back(p * 1.15) if p < 1 else 1 + 0.018 * math.sin((p - 1) * 2.2 + cx * 0.01)
    rot = (1 - eout(p)) * -8
    place(canvas, text_img(s, f, fill), cx, cy, sc, rot=rot, alpha=min(1, p * 3))
    if 0.15 < p < 1.6:  # sparkle burst around the word as it lands
        q = (p - 0.15) / 1.45; d = ImageDraw.Draw(canvas); r0 = f.getlength(s) / 2 + 30
        for i in range(12):
            a = i * math.pi / 6 + 0.3
            r1, r2 = r0 * (1.02 + 0.35 * eout(q)), r0 * (1.12 + 0.6 * eout(q))
            al = int(230 * (1 - q))
            d.line((cx + r1 * math.cos(a), cy + r1 * 0.45 * math.sin(a), cx + r2 * math.cos(a), cy + r2 * 0.45 * math.sin(a)),
                   fill=fill[:3] + (al,), width=6)

def heart(d, cx, cy, r, fill, outline=None):
    pts = []
    for i in range(80):
        t = 2 * math.pi * i / 80
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * r / 16, cy - y * r / 16))
    d.polygon(pts, fill=fill, outline=outline)
def drop(d, cx, cy, r, fill, outline=None):
    pts = [(cx, cy - 1.75 * r)]
    for i in range(61):
        a = math.radians(-55 + 290 * i / 60)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline)
def circle(d, cx, cy, r, fill, outline=None): d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=outline)
def star(d, cx, cy, r, fill, outline=None):
    pts = [(cx + (r if i % 2 == 0 else r * 0.45) * math.sin(math.pi * i / 5), cy - (r if i % 2 == 0 else r * 0.45) * math.cos(math.pi * i / 5)) for i in range(10)]
    d.polygon(pts, fill=fill, outline=outline)
ICONS = {"heart": heart, "drop": drop, "circle": circle, "star": star}

def image_layer(c, sc, p, t, dim=0.0):
    im = IMG.get(sc.get("img"))
    if not im: return
    z = sc.get("zoom", [1.0, 1.12]); fx, fy = sc.get("focus", [0.5, 0.5])
    if im["cut"]:
        base = sc.get("size", 0.85)
        s = (base * W / im["rgba"].width if not sc.get("native") else 1.0) * (z[0] + (z[1] - z[0]) * ease(p))
        if ANIM: s *= 0.7 + 0.3 * back(t / 0.55)
        cy = sc.get("y", 0.42) * H
        place(c, im["rgba"], W / 2 + (0.5 - fx) * im["rgba"].width * s * 0.6, cy + (0.5 - fy) * im["rgba"].height * s * 0.6 + 12 * math.sin(t * 1.3),
              s, rot=sc.get("rot", 0) * (p - 0.5) + (2.5 * math.sin(t * 1.7) if ANIM else 0), alpha=(1 - dim) * eout(t / 0.4))
    else:
        fr = cover(im["rgb"], p, z[0], z[1], fx, fy).convert("RGBA")
        if dim: fr = Image.blend(fr, Image.new("RGBA", (W, H), (0, 0, 0, 255)), dim)
        c.alpha_composite(fr)
    if sc.get("tint"):
        c.alpha_composite(Image.new("RGBA", (W, H), tuple(sc["tint"]) + (int(sc.get("tint_alpha", 70)),)))

def titles(c, sc, t, dur):
    y = sc.get("title_y", 300)
    if sc.get("title"):
        at = sc.get("title_at", 0) * dur
        stext(c, sc["title"], F_TITLE, W / 2, y, (t - at) / 0.45, col(sc.get("title_color"), ACC))
    if sc.get("sub"):
        at = sc.get("sub_at", 0.15) * dur
        f = F_DEV if any("\u0900" <= ch <= "\u097f" for ch in sc["sub"]) else F_SUB
        stext(c, sc["sub"], f, W / 2, y + 125, (t - at) / 0.4, col(sc.get("sub_color"), WHITE))

# ---------- real video clips (free stock footage, downloaded at render time) ----------
CLIPS_DIR = os.environ.get("CLIPS_DIR", "")
class ClipReader:
    """reads one clip as 1080x1920 frames at 30 fps, starting at `start` seconds, looping if short"""
    def __init__(self, path, start, speed=1.0):
        self.path, self.start, self.speed, self.p, self.pos, self.last = path, start, speed, None, 0, None
    def _open(self, i):
        if self.p: self.p.kill()
        vf = f"setpts=PTS/{self.speed},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}"
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-stream_loop", "-1", "-ss", str(self.start + i / FPS * self.speed),
                                   "-i", self.path, "-an", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                  stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.pos = i
    def get(self, i):
        if self.p is None or i < self.pos or i > self.pos + 90: self._open(i)
        while self.pos <= i:
            b = self.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            self.last = b; self.pos += 1
        return Image.frombuffer("RGB", (W, H), self.last) if self.last else Image.new("RGB", (W, H))
READERS = {}
def clip_layer(c, k, sc, t, p):
    key = (k, sc["clip"])
    for old in [x for x in READERS if x[0] not in (k, k - 1)]:  # long videos have dozens of scenes: close finished clips
        r_ = READERS.pop(old)
        if r_.p: r_.p.kill(); r_.p.wait()
    if key not in READERS:
        READERS[key] = ClipReader(os.path.join(CLIPS_DIR, f"{sc['clip']}.mp4"), sc.get("start", 0.0), sc.get("speed", 1.0))
    fr = READERS[key].get(int(round(t * FPS)))
    z = sc.get("zoom", [1.0, 1.08]); zz = z[0] + (z[1] - z[0]) * ease(p)
    fx, fy = sc.get("focus", [0.5, 0.5])
    if zz > 1.001:
        cw, ch = W / zz, H / zz; x0 = (W - cw) * fx; y0 = (H - ch) * fy
        fr = fr.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)
    if sc.get("blur"): fr = fr.filter(ImageFilter.GaussianBlur(sc["blur"]))
    fr = fr.convert("RGBA"); fr.alpha_composite(SHADE)
    if sc.get("clip_dim"): fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * sc["clip_dim"]))))
    c.alpha_composite(fr)
_sh = np.zeros((H, W, 4), np.uint8)
_ys = np.arange(H, dtype=np.float32)
_a = np.clip((560 - _ys) / 560, 0, 1) * 130 + np.clip((_ys - 1250) / 670, 0, 1) * 140 + 8
_sh[..., 3] = _a.astype(np.uint8)[:, None]
SHADE = Image.fromarray(_sh, "RGBA")

def _rng(v, p, d=0.0):
    """a scene value: a number, or [from, to] eased over the scene"""
    if v is None: return d
    if isinstance(v, list): return v[0] + (v[1] - v[0]) * ease(p)
    return v
def text_lines(c, sc, t, dur):
    y = sc.get("y", 520)
    for i, ln in enumerate(sc.get("lines", [])):
        f = {"huge": F("Anton.ttf", 210), "big": F_TITLE, "mid": F_BIG}.get(ln.get("size"), F_SUB)
        stext(c, ln["text"], f, W / 2 + ln.get("dx", 0), y + ln.get("dy", i * 170), (t - ln.get("at", 0.2 * i) * dur) / 0.4, col(ln.get("color")))
def character_layer(c, sc, t, dur):
    p = t / max(dur, 0.01); ch = sc.get("char", "flamingo")
    eat = sc.get("eat")
    if eat == "cycle": eat = 0.5 - 0.5 * math.cos(min(t, dur) * 2.4)
    else: eat = _rng(eat, p)
    if ch == "chick":
        im, head = CH.chick(t, pink=_rng(sc.get("pink"), p))
    else:
        wink = 1.0 if sc.get("wink_at") is not None and sc["wink_at"] * dur < t < sc["wink_at"] * dur + 0.5 else 0.0
        im, head = CH.flamingo(t, pink=_rng(sc.get("pink"), p, 1.0), eat=eat, leg=_rng(sc.get("leg"), p),
                               flap=sc.get("flap", 0.0), wave=sc.get("wave", 0.0), happy=sc.get("happy", 0.0), wink=wink,
                               look=tuple(sc.get("look", [-1, 0.3])))
    if sc.get("props"):
        props = [dict(pr, eaten=pr["eaten"] * dur) if pr.get("eaten") is not None else pr for pr in sc["props"]]
        pl = CH.props_layer(props, t, head); pl.alpha_composite(im); im = pl
    if sc.get("flip"): im = im.transpose(Image.FLIP_LEFT_RIGHT)
    s = sc.get("scale", 0.75)
    if sc.get("pop", True) and ANIM: s *= 0.6 + 0.4 * back(t / 0.5)
    sq = 1 + (0.03 * math.sin(t * 6.4) if ANIM else 0)  # gentle squash and stretch
    w, h = int(CH.BW * s / sq), int(CH.BH * s * sq)
    im = im.resize((w, h), Image.BILINEAR)
    gx, gy = sc.get("x", 0.5) * W, sc.get("ground", 0.71) * H
    c.alpha_composite(im, (int(gx - w / 2), int(gy - CH.GROUND / CH.BH * h)))

def scene(k, t, dur, gt):
    sc = LINES[k].get("scene", {}); typ = sc.get("type", "image"); p = t / max(dur, 0.01)
    c = background(gt)
    if sc.get("clip") is not None: clip_layer(c, k, sc, t, p)
    if typ == "image":
        image_layer(c, sc, p, t); titles(c, sc, t, dur)
    elif typ == "number":
        image_layer(c, sc, p, t, dim=0.65)
        v = sc["value"]; dd = sc.get("count_secs", 1.8); y = sc.get("y", 560)
        shown = v if isinstance(v, str) else int(round(v * eout(t / dd)))
        d = ImageDraw.Draw(c)
        if sc.get("top"): text(d, (W / 2, y - 230), sc["top"], fit(sc["top"], F_SUB, W - 100), (230, 230, 240))
        ns = f"{shown}{sc.get('suffix', '')}"; text(d, (W / 2, y), ns, fit(ns, F_NUM, W - 90), col(sc.get("color"), ACC))
        if sc.get("label"): text(d, (W / 2, y + 210), sc["label"], fit(sc["label"], F_SUB, W - 100), (230, 230, 240))
        for i, ln in enumerate(sc.get("after", [])):
            stext(c, ln["text"], F_BIG if ln.get("big") else F_SUB, W / 2, y + 380 + i * 130, (t - ln.get("at", 0.5) * dur) / 0.4, col(ln.get("color")))
    elif typ == "icons":
        image_layer(c, sc, p, t, dim=0.7)
        n = sc.get("count", 3); r = sc.get("r", 120); y = sc.get("y", 900); gap = W / (n + 1)
        d = ImageDraw.Draw(c); draw = ICONS[sc.get("icon", "heart")]
        hi = sc.get("highlight", []); labels = sc.get("labels", [])
        for i in range(n):
            q = back((t - 0.18 * i) / 0.45) if ANIM else eout((t - 0.18 * i) / 0.4)
            if q <= 0: continue
            on = (i in hi) and t > sc.get("highlight_at", 0.35) * dur
            pulse = 1 + (0.08 * math.sin(gt * 7) if on else 0)
            colr = col(sc.get("on_color"), (235, 60, 80)) if on else col(sc.get("color"), (110, 115, 130))
            draw(d, gap * (i + 1), y, r * q * pulse, colr + (255,), outline=(0, 0, 0, 160))
            if i < len(labels) and labels[i]:
                text(d, (gap * (i + 1), y + r * 1.35 + 30), labels[i], F_SMALL if len(labels[i]) > 8 else F_SUB, WHITE if on else (180, 180, 190))
        titles(c, sc, t, dur)
    elif typ == "compare":
        image_layer(c, sc, p, t, dim=0.75)
        d = ImageDraw.Draw(c); y = sc.get("y", 760)
        for j, side in enumerate(sc["sides"]):
            q = eout((t - 0.25 * j - 0.1) / 0.45)
            if q <= 0: continue
            cx = W * (0.27 + 0.46 * j)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            dl.rounded_rectangle((cx - 230, y - 300, cx + 230, y + 420), 40, fill=(255, 255, 255, 26), outline=(255, 255, 255, 70), width=3)
            text(dl, (cx, y - 220), side["label"], fit(side["label"], F_SUB, 420))
            ICONS[side.get("icon", "drop")](dl, cx, y, 110, col(side.get("color")) + (255,), outline=(0, 0, 0, 150))
            text(dl, (cx, y + 220), side["value"], fit(side["value"], F_BIG, 420), col(side.get("color")))
            if side.get("note"): text(dl, (cx, y + 330), side["note"], fit(side["note"], F_SMALL, 420), (220, 220, 230))
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * q))); c.alpha_composite(lay, (0, int(30 * (1 - q))))
        titles(c, sc, t, dur)
    elif typ in ("character", "clip"):
        if typ == "character" or sc.get("char"): character_layer(c, sc, t, dur)
        elif sc.get("props"):
            pl = CH.props_layer(sc["props"], t); s_ = sc.get("props_scale", 0.8)
            pl = pl.resize((int(CH.BW * s_), int(CH.BH * s_)), Image.BILINEAR)
            c.alpha_composite(pl, (int(W / 2 - pl.width / 2), int(sc.get("props_ground", 0.74) * H - CH.GROUND * s_)))
        text_lines(c, sc, t, dur); titles(c, sc, t, dur)
        if sc.get("badge"):
            b = sc["badge"]; q = back((t - b.get("at", 0.3) * dur) / 0.4)
            if q > 0:
                d = ImageDraw.Draw(c); bx, by = b.get("x", 0.78) * W, b.get("y", 0.4) * H; r = 120 * q
                d.ellipse((bx - r, by - r, bx + r, by + r), fill=ACC + (255,), outline=(0, 0, 0, 200), width=6)
                text(d, (bx, by - 10), b["text"], fit(b["text"], F_BIG, int(1.45 * r) + 1), (30, 20, 30))
                if b.get("small"): text(d, (bx, by + 62 * q), b["small"], F_SMALL, (30, 20, 30))
    elif typ == "text":
        image_layer(c, sc, p, t, dim=sc.get("dim", 0.6))
        y = sc.get("y", 520)
        for i, ln in enumerate(sc.get("lines", [])):
            f = {"huge": F("Anton.ttf", 210), "big": F_TITLE, "mid": F_BIG}.get(ln.get("size"), F_SUB)
            stext(c, ln["text"], f, W / 2, y + ln.get("dy", i * 170), (t - ln.get("at", 0.2 * i) * dur) / 0.4, col(ln.get("color")))
            if ln.get("strike") and t > (ln.get("strike_at", 0.5)) * dur:
                d = ImageDraw.Draw(c); ff = fit(ln["text"], f, W - 90); w = ff.getlength(ln["text"]) / 2 + 20
                q = eout((t - ln["strike_at"] * dur) / 0.3); yy0 = y + ln.get("dy", i * 170)
                d.line((W / 2 - w, yy0, W / 2 - w + 2 * w * q, yy0), fill=(235, 50, 50, 255), width=16)
    else:  # end card
        if sc.get("char"): character_layer(c, sc, t, dur)
        elif sc.get("clip") is None: image_layer(c, sc, p, t, dim=0.35)
        stext(c, sc.get("title", "FOLLOW"), F_TITLE, W / 2, 330, t / 0.4, ACC)
        stext(c, sc.get("sub", "for facts that sound fake"), F_SUB, W / 2, 470, (t - 0.4) / 0.4)
        stext(c, sc.get("sub2", "but are 100% true"), F_SUB, W / 2, 545, (t - 0.7) / 0.4)
        stext(c, "@gazabgyani" if S.get("lang") == "en" else "@gazab_gyani", F_SUB, W / 2, 640, (t - 1.0) / 0.4, ACC)
    return c

# ---------- captions: spread each line's chunks over its voice time by length ----------
cap_events = []
for k, ln in enumerate(LINES):
    a, b = VB[k]; chunks = ln.get("cap", [])
    if not chunks: continue
    lens = np.array([len(x) for x in chunks], float); share = lens / lens.sum() * (b - a); acc = a
    for x, sh in zip(chunks, share): cap_events.append([acc, acc + sh, x]); acc += sh
for i in range(len(cap_events) - 1):
    cap_events[i][1] = max(cap_events[i][1], min(cap_events[i + 1][0], cap_events[i][1] + 0.8))
def caption(c, gt):
    ev = [e for e in cap_events if e[0] - 0.05 <= gt < e[1]]
    if not ev: return
    st, en, s = ev[-1]; q = (gt - st) / 0.18; d = ImageDraw.Draw(c)
    words = s.split(); lines, cur = [], []
    for w_ in words:
        if F_CAP.getlength(" ".join(cur + [w_])) > (2300 if LANDSCAPE else 900) and cur: lines.append(cur); cur = [w_]
        else: cur.append(w_)
    lines.append(cur)
    n_on = int(len(words) * min(1, (gt - st) / max(0.3, (en - st) * 0.7))) + 1
    y0 = S.get("caption_y", 1460) - (len(lines) - 1) * 40; i = 0
    for li, ln in enumerate(lines):
        x = W / 2 - F_CAP.getlength(" ".join(ln)) / 2
        for w_ in ln:
            i += 1
            core = w_.strip(".,!?\"'\u201c\u201d:;")
            cc = ACC if (core.isupper() and len(core) > 1) or any(ch.isdigit() for ch in core) else WHITE
            if i <= n_on:
                yv = y0 + li * 82
                if ANIM and i == n_on and (gt - st) < (en - st) * 0.75:
                    wl = F_CAP.getlength(w_)
                    d.rounded_rectangle((x - 12, yv - 44, x + wl + 12, yv + 42), 20, fill=ACC + (235,))
                    d.text((x, yv - 6 * (1 - eout(q))), w_, font=F_CAP, fill=(20, 20, 20), anchor="lm")
                else:
                    d.text((x, yv + 4 * (1 - eout(q))), w_, font=F_CAP, fill=cc, anchor="lm", stroke_width=7, stroke_fill=(0, 0, 0))
            x += F_CAP.getlength(w_ + " ")

# ---------- subscribe / follow button: slides in, gets tapped, turns grey, slides out ----------
# Only a picture of the button: YouTube has no clickable buttons inside a video that a script can add.
NUDGE = ("SUBSCRIBE", "SUBSCRIBED", (235, 30, 35)) if S.get("lang") == "en" else ("FOLLOW", "FOLLOWING", (24, 119, 242))
NUDGE_SECS = 2.6
def nudge_times():
    """start times: after the first surprise in a Short (about 55% in), three times in a long video, never over the end card"""
    end = STARTS[len(LINES) - 1] if LINES[-1].get("scene", {}).get("type") == "end" else TOTAL
    ts = [x * end for x in ((0.15, 0.5, 0.85) if LANDSCAPE else (0.55,))]
    return [t for t in ts if t + NUDGE_SECS < end]
NUDGES = nudge_times()
F_BTN = F("Poppins-ExtraBold.ttf", 58)
def button(tapped, press=1.0):
    label, bg = (NUDGE[1], (95, 95, 100)) if tapped else (NUDGE[0], NUDGE[2])
    tw = F_BTN.getlength(label); w, h = int(tw + 110), 124
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 28, w + 20, h + 28), h // 2, fill=(0, 0, 0, 110))
    d.rounded_rectangle((20, 20, w + 20, h + 20), h // 2, fill=bg + (255,), outline=(255, 255, 255, 255), width=5)
    d.text((im.width / 2, h / 2 + 20), label, font=F_BTN, fill=WHITE, anchor="mm")
    return im if press == 1 else im.resize((int(im.width * press), int(im.height * press)), Image.LANCZOS)
def tap_icon(c, x, y, ring):
    d = ImageDraw.Draw(c)
    if ring > 0: d.ellipse((x - 90 * ring, y - 90 * ring, x + 90 * ring, y + 90 * ring), outline=(255, 255, 255, int(230 * (1 - ring))), width=8)
    pts = [(0, 0), (0, 92), (22, 72), (38, 106), (56, 98), (41, 65), (70, 63)]   # a mouse-pointer arrow
    d.polygon([(x + a, y + b) for a, b in pts], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=5)
def nudge(c, gt):
    for t0 in NUDGES:
        t = gt - t0
        if not 0 <= t < NUDGE_SECS: continue
        q = back(t / 0.35) if t < NUDGE_SECS - 0.3 else ease((NUDGE_SECS - t) / 0.3)
        press = 1 - 0.1 * max(0, 1 - abs(t - 1.15) / 0.12)
        im = button(t > 1.15, press)
        cx, cy = W / 2, (S.get("caption_y", 1460) - 235) + (1 - q) * 160
        if t < 0.35 or t > NUDGE_SECS - 0.3: im.putalpha(im.getchannel("A").point(lambda v: int(v * min(1, max(0, q)))))
        c.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
        if 0.45 < t < 1.75:
            m = eout((t - 0.45) / 0.55)
            tap_icon(c, cx + 150 + 220 * (1 - m), cy + 12 + 190 * (1 - m), min(1, max(0, (t - 1.15) / 0.4)))

CREDIT = S.get("credit_line", "")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from watermark import strip as _wm_strip
WATERMARK = _wm_strip(f"{FONTS}/Poppins-SemiBold.ttf", 44, 54, 18, 56) if LANDSCAPE else _wm_strip(f"{FONTS}/Poppins-SemiBold.ttf")
WM_XY = ((W - WATERMARK.width) // 2, 110 - WATERMARK.height // 2)
_wm = np.asarray(WATERMARK).astype(np.float32)
WM_RGB, WM_A = _wm[..., :3], _wm[..., 3:] / 255.0
def finish(c, gt):
    d = ImageDraw.Draw(c)
    if ANIM:
        d.rectangle((0, 0, W, 10), fill=(255, 255, 255, 40)); d.rectangle((0, 0, int(W * min(1, gt / TOTAL)), 10), fill=ACC + (230,))
    if CREDIT: d.text((W / 2, H - 70), CREDIT, font=fit(CREDIT, F_TINY, W - 80), fill=(255, 255, 255, 150), anchor="mm")
    a = np.asarray(c.convert("RGB")).astype(np.float32) * VIGNETTE
    a += np.repeat(np.repeat(GRAIN[int(gt * FPS) % len(GRAIN)], 2, 0), 2, 1)[..., None]
    # handles watermark (YouTube, Instagram, Facebook) goes on last, so the vignette doesn't dim it
    x0, y0 = WM_XY; h, w = WM_A.shape[:2]
    a[y0:y0 + h, x0:x0 + w] = a[y0:y0 + h, x0:x0 + w] * (1 - WM_A) + WM_RGB * WM_A
    return np.clip(a, 0, 255).astype(np.uint8)

def frame(gt, with_caps=True):
    k = max(0, min(len(LINES) - 1, int(np.searchsorted(STARTS, gt, side="right") - 1)))
    t = gt - STARTS[k]; dur = STARTS[k + 1] - STARTS[k]
    c = scene(k, t, dur, gt)
    TR = 0.32
    if 0 < t < TR and k > 0:
        pd = STARTS[k] - STARTS[k - 1]; prev = scene(k - 1, pd - 0.01, pd, gt); q = ease(t / TR)
        if not ANIM:
            c = Image.blend(prev, c, q)
        elif k % 3 == 1:  # push left with a light blur
            off = int(W * q); out = Image.new("RGBA", (W, H))
            out.paste(prev, (-off, 0)); out.paste(c, (W - off, 0))
            c = out.filter(ImageFilter.BoxBlur(int(14 * math.sin(math.pi * q)))) if 0.1 < q < 0.9 else out
        elif k % 3 == 2:  # push up
            off = int(H * q); out = Image.new("RGBA", (W, H))
            out.paste(prev, (0, -off)); out.paste(c, (0, H - off))
            c = out.filter(ImageFilter.BoxBlur(int(14 * math.sin(math.pi * q)))) if 0.1 < q < 0.9 else out
        else:  # zoom punch with a white flash
            z = 1.25 - 0.25 * q; cw, ch = W / z, H / z
            c = c.transform((W, H), Image.EXTENT, ((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2), Image.BILINEAR)
            c = Image.blend(prev, c, min(1, q * 1.6))
            c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - q)))))
    if ANIM and k > 0 and TR <= t < TR + 0.3:  # small camera shake as the new scene lands
        a = 1 - (t - TR) / 0.3; dx = int(10 * a * math.sin(t * 90)); dy = int(8 * a * math.cos(t * 77))
        c = c.transform((W, H), Image.AFFINE, (1, 0, dx, 0, 1, dy), Image.BILINEAR)
    if with_caps: caption(c, gt); nudge(c, gt)
    return finish(c, gt)

if EXTRA and EXTRA.endswith(".jpg"):  # cover image
    cv = S.get("cover", {}); k = cv.get("line", 0)
    c = scene(k, cv.get("t", 2.5), STARTS[k + 1] - STARTS[k], 1.0)
    c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 70)))
    for i, ln in enumerate(cv.get("lines", [])):
        f = F("Anton.ttf", ln.get("size", 170)); f = fit(ln["text"], f, W - 80)
        d = ImageDraw.Draw(c); text(d, (W / 2, cv.get("y", 1250) + i * (ln.get("size", 170) + 20)), ln["text"], f, col(ln.get("color")))
    Image.fromarray(finish(c, 0)).resize((OUT_W, OUT_H), Image.LANCZOS).save(EXTRA, quality=92); sys.exit()
if EXTRA:
    for i, ts in enumerate(EXTRA.split(",")):
        Image.fromarray(frame(float(ts))).resize((OUT_W // 3, OUT_H // 3)).save(f"{os.path.dirname(OUT)}/p_{i}.png")
    sys.exit()
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-"] + (["-vf", f"scale={OUT_W}:{OUT_H}:flags=lanczos"] if LANDSCAPE else []) + ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
nf = int(TOTAL * FPS); f0, f1 = int(os.environ.get("F0", 0)), int(os.environ.get("F1", nf))
for f in range(f0, min(f1, nf)):
    ff.stdin.write(frame(f / FPS).tobytes())
    if (f - f0) % 300 == 0: print("frame", f, "of", f1, flush=True)
ff.stdin.close(); ff.wait(); print("part done", f0, f1)
