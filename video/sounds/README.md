# Sound shelf
Real little sounds for the videos, used by `video/engine/effects.py` through `"fx"` in a script.
Made with [Earshot](https://github.com/leonxlnx/earshot) (MIT licence, version 613c867), which learned them from public-domain recordings.
Only soft, round sounds belong here: rough ones (boiling, ice, coins, wind) were taken out on 31 December 2026.
New sound: `earshot make "a ship horn, 2 seconds" -o horn.wav`, listen, then `ffmpeg -i horn.wav -ac 1 -ar 44100 -c:a libvorbis -q:a 3 horn.ogg`.

The public (`laugh1` to `laugh4` after a joke, `laughbig1` to `laughbig3` after the best ones; long ones since 31 December 2026, for they must laugh out like in a sitcom) is real: people recorded in a room, given free by their makers (CC0) on
[Freesound](https://freesound.org), taken from the open set FSD50K. Freesound numbers in this order: 262983 (Alcappuccino), 242236 (ehohnke), 333403 (jayfrosting), 242232 (ehohnke); 262981, 262982 (Alcappuccino), 346682 (Adam_N).
