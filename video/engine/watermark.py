"""Small watermark with the channel handles: each platform's icon followed by its handle, no platform names.
Drawn once as a transparent strip and placed near the top, clear of the captions and of the
Shorts/Reels buttons on the right and at the bottom."""
from PIL import Image, ImageDraw, ImageFont

HANDLES = [("youtube", "@gazabgyani"), ("instagram", "@gazab_gyani"), ("facebook", "Gazab Gyani")]

def _icon(kind, size):
    k = 4; s = size * k                      # draw large, then shrink for smooth edges
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == "youtube":
        d.rounded_rectangle((0, s * 0.16, s, s * 0.84), int(s * 0.2), fill=(255, 0, 0, 255))
        cx, cy = s * 0.52, s * 0.5
        d.polygon([(cx - s * 0.13, cy - s * 0.17), (cx - s * 0.13, cy + s * 0.17), (cx + s * 0.18, cy)], fill=(255, 255, 255, 255))
    elif kind == "instagram":
        import numpy as np
        yy, xx = np.mgrid[0:s, 0:s]
        t = ((s - yy) + xx) / (2.0 * s)        # 0 at bottom-left, 1 at top-right
        stops = np.array([[254, 218, 117], [214, 41, 118], [79, 91, 213]], float)
        u = np.clip(t * 2, 0, 1)[..., None]; v = np.clip(t * 2 - 1, 0, 1)[..., None]
        rgb = np.where(t[..., None] < 0.5, stops[0] + (stops[1] - stops[0]) * u, stops[1] + (stops[2] - stops[1]) * v)
        g = Image.fromarray(np.dstack([rgb, np.full((s, s), 255.0)]).astype(np.uint8), "RGBA")
        m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, s, s), int(s * 0.28), fill=255)
        im.paste(g, (0, 0), m); d = ImageDraw.Draw(im)
        w = int(s * 0.08)
        d.rounded_rectangle((s * 0.2, s * 0.2, s * 0.8, s * 0.8), int(s * 0.18), outline=(255, 255, 255, 255), width=w)
        d.ellipse((s * 0.36, s * 0.36, s * 0.64, s * 0.64), outline=(255, 255, 255, 255), width=w)
        d.ellipse((s * 0.65, s * 0.27, s * 0.73, s * 0.35), fill=(255, 255, 255, 255))
    elif kind == "facebook":
        d.ellipse((0, 0, s, s), fill=(8, 102, 255, 255))
        w = s * 0.1
        d.rectangle((s * 0.45, s * 0.36, s * 0.45 + w * 1.25, s), fill=(255, 255, 255, 255))          # stem
        d.rectangle((s * 0.33, s * 0.48, s * 0.70, s * 0.48 + w), fill=(255, 255, 255, 255))         # crossbar
        d.arc((s * 0.45, s * 0.17, s * 0.80, s * 0.52), 180, 300, fill=(255, 255, 255, 255), width=int(w * 1.25))  # top hook
    return im.resize((size, size), Image.LANCZOS)

def strip(font_path, text_size=26, icon=32, gap=12, space=34, alpha=240, handles=None):
    f = ImageFont.truetype(font_path, text_size)
    parts = []
    for kind, h in handles or HANDLES:
        tw = int(f.getlength(h)); parts.append((kind, h, tw))
    width = sum(icon + gap + tw for _, _, tw in parts) + space * (len(parts) - 1) + 8
    hgt = max(icon, text_size + 12) + 8
    im = Image.new("RGBA", (width, hgt), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 4
    for kind, h, tw in parts:
        ic = _icon(kind, icon)
        a = ic.split()[3].point(lambda v: v * alpha // 255); ic.putalpha(a)
        im.alpha_composite(ic, (x, (hgt - icon) // 2))
        x += icon + gap
        d.text((x, hgt // 2), h, font=f, fill=(255, 255, 255, alpha), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0, 170))
        x += tw + space
    return im
