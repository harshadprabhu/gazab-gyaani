# Original cartoon characters for Gazab Gyaani, drawn in code (no outside art).
# Each draw_* function draws on a 2x canvas so edges come out smooth after reduce(2).
import math
from PIL import Image, ImageDraw

SS = 2          # supersampling
BW, BH = 1000, 1400   # character box at 1x; ground line at y=GROUND
GROUND = 1260
INK = (52, 18, 36, 255)

def lerp(a, b, q): return tuple(int(x + (y - x) * q) for x, y in zip(a, b))
def clamp(p): return min(1.0, max(0.0, p))
def ease(p): p = clamp(p); return p * p * (3 - 2 * p)

def bez(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        pts.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return pts

class Pen:
    """drawing helper in 1x coordinates on a 2x canvas"""
    def __init__(self):
        self.im = Image.new("RGBA", (BW * SS, BH * SS), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def s(self, pts): return [(x * SS, y * SS) for x, y in pts]
    def ell(self, cx, cy, rx, ry, fill, ow=6):
        if ow: self.d.ellipse(((cx - rx - ow) * SS, (cy - ry - ow) * SS, (cx + rx + ow) * SS, (cy + ry + ow) * SS), fill=INK)
        self.d.ellipse(((cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS), fill=fill)
    def poly(self, pts, fill, ow=6):
        if ow: self.d.line(self.s(pts + [pts[0]]), fill=INK, width=int(ow * 2 * SS), joint="curve")
        self.d.polygon(self.s(pts), fill=fill)
    def tube(self, pts, r, fill, ow=6):
        for x, y in pts:
            if ow: self.d.ellipse(((x - r - ow) * SS, (y - r - ow) * SS, (x + r + ow) * SS, (y + r + ow) * SS), fill=INK)
        for x, y in pts:
            self.d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=fill)
    def line(self, pts, w, fill):
        self.d.line(self.s(pts), fill=fill, width=int(w * SS), joint="curve")
    def done(self): return self.im.reduce(SS)

def rot(pts, cx, cy, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]

def eye(pen, x, y, r, t, blink=0.0, look=(-1, 0.3), skin=(255, 255, 255, 255)):
    pen.ell(x, y, r, r * 1.08, (255, 255, 255, 255), ow=5)
    jx = look[0] * r * 0.35 + math.sin(t * 9.0) * r * 0.06; jy = look[1] * r * 0.35 + math.cos(t * 7.0) * r * 0.05
    pen.ell(x + jx, y + jy, r * 0.48, r * 0.52, (25, 15, 25, 255), ow=0)
    pen.ell(x + jx - r * 0.16, y + jy - r * 0.2, r * 0.15, r * 0.15, (255, 255, 255, 255), ow=0)
    if blink > 0:  # eyelid comes down
        h = 2 * r * 1.1 * blink
        pen.d.rectangle(((x - r - 6) * SS, (y - r * 1.1 - 6) * SS, (x + r + 6) * SS, (y - r * 1.1 + h) * SS), fill=skin)
        pen.line([(x - r - 2, y - r * 1.1 + h), (x + r + 2, y - r * 1.1 + h)], 5, INK)

def blink_at(t, every=3.1, off=0.0):
    ph = (t + off) % every
    return max(0.0, 1 - abs(ph - 0.12) / 0.12) if ph < 0.24 else 0.0

GREY_BODY, PINK_BODY = (232, 228, 230), (255, 112, 165)
GREY_WING, PINK_WING = (196, 192, 198), (232, 66, 128)
GREY_LEG, PINK_LEG = (205, 192, 195), (244, 128, 160)

def flamingo(t, pink=1.0, eat=0.0, leg=0.0, flap=0.0, wave=0.0, happy=0.0, wink=0.0, look=(-1, 0.3)):
    """adult flamingo facing left. eat: 0 head up .. 1 head down at the water. leg: 0 two legs .. 1 one leg tucked."""
    pen = Pen()
    body = lerp(GREY_BODY, PINK_BODY, pink) + (255,); wing = lerp(GREY_WING, PINK_WING, pink) + (255,)
    legc = lerp(GREY_LEG, PINK_LEG, pink) + (255,)
    bob = 8 * math.sin(t * 3.2) * (1 - eat * 0.6)
    hip = (560, 760 + bob)
    pen.d.ellipse(((hip[0] - 130) * SS, (GROUND - 16) * SS, (hip[0] + 130) * SS, (GROUND + 16) * SS), fill=(0, 0, 0, 70))
    # legs (back-bending "knee" like a real flamingo)
    for i, dx in enumerate((-18, 22)):
        up = leg if i == 1 else 0.0
        top = (hip[0] + dx, hip[1] + 40)
        knee = (hip[0] + dx + 26 - 60 * up, 1000 - 170 * up + bob * 0.3)
        foot = (hip[0] + dx - 10 + 40 * up, GROUND - 330 * up)
        pen.line([top, knee, foot], 26, INK); pen.line([top, knee, foot], 15, legc)
        pen.ell(knee[0], knee[1], 13, 13, legc, ow=5)
        if up < 0.6:
            pen.poly([(foot[0] - 50, foot[1] + 6), (foot[0] + 22, foot[1] - 8), (foot[0] + 26, foot[1] + 10)], legc, ow=5)
    # tail feathers
    pen.poly([(700, 700 + bob), (800, 660 + bob), (770, 735 + bob), (815, 760 + bob), (700, 790 + bob)], wing)
    # body
    pen.ell(590, 720 + bob, 180, 112, body)
    # neck: S-curve that blends between "up" and "eating" poses
    e = ease(eat)
    up_pts = [(460, 680), (250, 620), (560, 470), (380, 320)]
    dn_pts = [(450, 690), (330, 720), (270, 960), (300, 1150)]
    P = [(a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e + bob) for a, b in zip(up_pts, dn_pts)]
    sway = 10 * math.sin(t * 2.1) * (1 - e)
    P[3] = (P[3][0] + sway, P[3][1]); P[2] = (P[2][0] + sway * 0.5, P[2][1])
    pen.tube(bez(*P, n=46), 27, body)
    hx, hy = P[3]
    # wing (flaps or waves)
    fa = math.radians(-8 + 22 * math.sin(t * 14) * flap - 55 * wave * (0.6 + 0.4 * math.sin(t * 9)))
    wpts = [(610 + 135 * math.cos(a), 705 + 62 * math.sin(a)) for a in [i * math.pi / 12 for i in range(25)]]
    wpts = rot([(x, y + bob) for x, y in wpts], 500, 700 + bob, fa)
    pen.poly(wpts, wing, ow=5)
    # head, cheek, eye, beak
    pen.ell(hx, hy, 68, 64, body)
    pen.ell(hx + 22, hy + 26, 16, 10, lerp((235, 200, 205), (255, 70, 120), pink) + (180,), ow=0)
    if wink > 0.5:
        pen.line([(hx - 22, hy - 12), (hx + 14, hy - 20)], 7, INK)
    else:
        eye(pen, hx - 4, hy - 18, 31, t, blink_at(t), look, skin=body)
    tilt = math.radians(70 * e)
    beak = [(hx - 50, hy - 14), (hx - 140, hy - 6), (hx - 168, hy + 40), (hx - 150, hy + 92), (hx - 128, hy + 86), (hx - 118, hy + 40), (hx - 48, hy + 34)]
    tip = [(hx - 158, hy + 22), (hx - 168, hy + 40), (hx - 150, hy + 92), (hx - 128, hy + 86), (hx - 124, hy + 30)]
    beak = rot(beak, hx, hy, tilt); tip = rot(tip, hx, hy, tilt)
    pen.poly(beak, (252, 236, 208, 255), ow=5); pen.poly(tip, (40, 30, 34, 255), ow=0)
    if happy > 0:  # little smile line under the eye
        pen.line(rot([(hx - 30, hy + 30), (hx - 8, hy + 40), (hx + 10, hy + 34)], hx, hy, tilt), 5, INK)
    return pen.done(), (hx, hy)

def chick(t, pink=0.0, look=(-1, 0.2)):
    """fluffy grey flamingo chick"""
    pen = Pen(); bob = 10 * abs(math.sin(t * 4.0))
    fluff = lerp((200, 200, 206), (255, 160, 190), pink) + (255,)
    cx, cy = 520, 1010 - bob
    for i, dx in enumerate((-40, 40)):
        pen.line([(cx + dx, cy + 90), (cx + dx + 6, GROUND - 4)], 30, INK); pen.line([(cx + dx, cy + 90), (cx + dx + 6, GROUND - 4)], 18, (120, 118, 124, 255))
        pen.poly([(cx + dx - 40, GROUND), (cx + dx + 30, GROUND - 10), (cx + dx + 32, GROUND + 8)], (120, 118, 124, 255), ow=4)
    for k in range(18):  # fuzzy edge
        a = k * math.tau / 18 + 0.2 * math.sin(t * 2 + k)
        pen.ell(cx + 138 * math.cos(a), cy + 112 * math.sin(a), 30, 30, fluff, ow=5)
    pen.ell(cx, cy, 140, 116, fluff, ow=0)
    hx, hy = cx - 120, cy - 150 + 6 * math.sin(t * 3)
    pen.tube(bez((cx - 60, cy - 40), (cx - 110, cy - 60), (cx - 100, cy - 110), (hx, hy), n=20), 30, fluff)
    for k in range(9):
        a = k * math.tau / 9
        pen.ell(hx + 62 * math.cos(a), hy + 58 * math.sin(a), 18, 18, fluff, ow=4)
    pen.ell(hx, hy, 64, 60, fluff, ow=0)
    eye(pen, hx - 6, hy - 10, 27, t, blink_at(t, 2.6, 0.7), look, skin=fluff)
    pen.poly([(hx - 50, hy + 4), (hx - 110, hy + 18), (hx - 52, hy + 30)], (60, 56, 60, 255), ow=4)
    return pen.done(), (hx, hy)

def shrimp(pen, x, y, s, t, ph=0.0):
    """small smiling shrimp, drawn onto an existing Pen"""
    col = (255, 138, 104, 255); wig = math.sin(t * 6 + ph) * 0.25
    pts = [(x + s * 60 * math.cos(math.pi * (0.15 + 0.9 * i / 6) + wig * 0.3), y + s * 50 * math.sin(math.pi * (0.15 + 0.9 * i / 6))) for i in range(7)]
    for i, (px, py) in enumerate(pts):
        r = s * (24 - i * 2.4)
        pen.ell(px, py, r, r, col, ow=4)
    tx, ty = pts[-1]
    pen.poly([(tx, ty), (tx - s * 34, ty - s * 6 + wig * 20), (tx - s * 28, ty + s * 24)], (255, 110, 90, 255), ow=4)
    hx, hy = pts[0]
    pen.line([(hx + s * 10, hy - s * 14), (hx + s * 70, hy - s * 70 + wig * 30)], 4, INK)
    pen.line([(hx + s * 2, hy - s * 18), (hx + s * 40, hy - s * 90 - wig * 30)], 4, INK)
    pen.ell(hx + s * 6, hy - s * 6, s * 7, s * 7, (20, 10, 20, 255), ow=0)

def algae(pen, x, y, s, t, ph=0.0):
    for i in range(3):
        a = ph + i * 2.1
        pen.ell(x + s * 26 * math.cos(a) + 6 * math.sin(t * 2 + i), y + s * 20 * math.sin(a), s * 22, s * 18, (90, 190, 110, 255), ow=4)

def props_layer(props, t, eat_head=None):
    pen = Pen()
    for i, pr in enumerate(props):
        x, y = pr.get("x", 300), pr.get("y", 1180)
        fy = 14 * math.sin(t * 2.4 + i)
        if pr.get("eaten") and eat_head is not None:  # pulled into the beak at the given time
            q = clamp((t - pr["eaten"]) / 0.35)
            if q >= 1: continue
            x = x + (eat_head[0] - 100 - x) * q; y = y + (eat_head[1] + 60 - y) * q
        if pr["kind"] == "shrimp": shrimp(pen, x, y + fy, pr.get("s", 1.0), t, i)
        elif pr["kind"] == "algae": algae(pen, x, y + fy, pr.get("s", 1.0), t, i)
        elif pr["kind"] == "plate":
            pen.ell(x, y, 190, 44, (245, 245, 250, 255)); pen.ell(x, y - 4, 140, 28, (225, 228, 236, 255), ow=0)
        elif pr["kind"] == "water":
            pen.d.ellipse(((x - 330) * SS, (y - 46) * SS, (x + 330) * SS, (y + 46) * SS), fill=(80, 160, 220, 150))
            for k in range(3):
                r = 40 + ((t * 60 + k * 40) % 120)
                pen.d.ellipse(((x - 170 - r) * SS, (y - r * 0.25) * SS, (x - 170 + r) * SS, (y + r * 0.25) * SS), outline=(220, 240, 255, 140), width=3 * SS)
    return pen.done()
