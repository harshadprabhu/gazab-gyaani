"""Draws video/engine/handles-youtube.png, -instagram.png and -facebook.png: the dark band with our name on that platform. Run again after changing a name."""
import sys; sys.path.insert(0, "video/engine")
from PIL import Image, ImageDraw
import watermark
k = 4
for one in list(watermark.HANDLES):  # each copy of a video shows only the name of the platform it is posted on
    S = watermark.strip("video/fonts/Poppins-ExtraBold.ttf", 44, 58, 12, 24, 255, [one]); W, H = S.width + 56, 96
    im = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, W * k - 1, H * k - 1), H * k // 2, fill=(14, 8, 30, 185))
    im = im.resize((W, H), Image.LANCZOS); im.alpha_composite(S, (28, (H - S.height) // 2)); im.save(f"video/engine/handles-{one[0]}.png"); print(one[0], im.size)
