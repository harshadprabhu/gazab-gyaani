# Gazab Gyaani daily videos

The **Daily video** workflow runs six times a day. At 7, 10, 13, 16 and 22 India time it takes the first
folder in `video/queue/` and makes the Short twice, in English (YouTube) and Hindi (Instagram, Facebook).
At 19:00 it makes a long widescreen English video from `video/queue_long/` for YouTube. Each is uploaded to
YouTube as **private** and its folder moves to `video/done/` or `video/done_long/` with the video id.
The hourly **Publish job** makes finished videos public while the repository variable `AUTO_PUBLISH` is `true`.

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
