"""Draws video/engine/handles.png, the dark band with our YouTube, Instagram and Facebook names. Run again after changing a name."""
import sys; sys.path.insert(0, "video/engine")
from PIL import Image, ImageDraw
from watermark import strip
S = strip("video/fonts/Poppins-ExtraBold.ttf", 35, 48, 9, 24, 255); W, H = S.width + 44, 82; k = 4
im = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, W * k - 1, H * k - 1), H * k // 2, fill=(14, 8, 30, 185))
im = im.resize((W, H), Image.LANCZOS); im.alpha_composite(S, (22, (H - S.height) // 2)); assert W <= 1050, W  # must fit the 1080 wide picture
im.save("video/engine/handles.png"); print(im.size)
