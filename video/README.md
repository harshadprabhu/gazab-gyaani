# Gazab Gyaani daily videos

1. **Make videos for stock** makes every video in `video/whatif/` ahead of time and keeps it in a private draft release.
2. **Daily video** takes the next approved one, uploads it to YouTube as **private** and moves its folder to `video/done/`:
   up to 5 a day, with up to 3 waiting.
3. **Publish job** makes one public at each posting time, on YouTube, Instagram and Facebook together: 19:00 (the main one),
   13:00 and 21:30 India time (`tools/slots.py`), while the repository variable `AUTO_PUBLISH` is `true`.

The older fact videos in `queue/` and `queue_long/` are only made by hand.

- `queue/NNN-slug/script.json` plus its pictures: one video. Facts come from the listed sources;
  pictures are public domain or licensed, with credits in the script.
- `engine/`: voice (Supertonic 3, free), original music made in code, animated scenes, sound effects, mix.
- `fonts/`: Anton, Poppins, Baloo 2, Noto Sans Devanagari (SIL Open Font License, texts beside them).
- Rule: words on screen must say what the voice is saying at that moment.
- To test without uploading: Actions > Daily video > Run workflow (dry run is on by default).

## 3D "what if" videos

Each video is a folder in `video/whatif/` with a `script.json`; how to write one: `video/whatif/GUIDE.md`.
The people and things come from `video/engine3d/kit.js` and `stage.js`, the voices from `video/engine/voice_fun.py`.
`video/engine3d/make3d.sh video/whatif/<NAME> OUT_DIR` makes the video. The "Make videos for stock" job does the same on
GitHub and keeps the videos in a draft release until `Daily video` takes them. The stock job never posts.
Map outlines: Natural Earth (public domain).
