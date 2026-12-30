# Blender characters (on trial, nothing here is posted yet)
Mummy is built on "Rain" by Blender Studio, licence CC-BY: every video that uses her must credit it in the description:
`Character rig: Rain (CC-BY) Blender Foundation | studio.blender.org`

Only characters that Blender Studio offers for open download are used. "Storm" and "Vincent" are for its paying members: do not use them without a membership.

1. `pip install bpy==5.3.1` (Python 3.13); the rig goes to `$BL_DIR/rigs/rain/f.blend` (download link on studio.blender.org/characters/rain).
2. `mum.py` builds Mummy: hair, blouse, saree, jewellery -> `mummy.blend`
3. `sim.py scold 171` lets the saree fall and move -> `saree.npz` (again after every change of body movement, not for face changes)
4. `film.py scold 540 960 12 START STEP OUTDIR THREADS` draws the frames; several can run side by side with different START.
`scold.py` is one scene: acting, lips, eyes, camera. It reads `v1/said.json` (loudness and word times of the voice).
