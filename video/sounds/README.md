# Sound shelf
Real little sounds for the videos, used by `video/engine/effects.py` through `"fx"` in a script.
Made with [Earshot](https://github.com/leonxlnx/earshot) (MIT licence, version 613c867), which learned them from public-domain recordings.
Only soft, round sounds belong here: rough ones (boiling, ice, coins, wind) were taken out on 31 December 2026.
New sound: `earshot make "a ship horn, 2 seconds" -o horn.wav`, listen, then `ffmpeg -i horn.wav -ac 1 -ar 44100 -c:a libvorbis -q:a 3 horn.ogg`.
