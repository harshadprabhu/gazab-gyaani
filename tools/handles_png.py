"""Draws video/engine/handles.png, the strip with our YouTube, Instagram and Facebook names. Run again after changing a name."""
import sys; sys.path.insert(0, "video/engine")
from watermark import strip
im = strip("video/fonts/Poppins-SemiBold.ttf", 33, 42, 11, 32, 245); im.save("video/engine/handles.png"); print(im.size)
