# Gazab Gyaani daily videos

The **Daily video** workflow runs six times a day, every 4 hours (7, 11, 15, 19, 23 and 3 India time). Each run takes the first
folder in `video/queue/`, makes the Short, uploads it to YouTube as **private**, and moves the
folder to `video/done/` with the video id. A video goes public only when Harshad says so for that video.

- `queue/NNN-slug/script.json` plus its pictures: one video. Facts come from the listed sources;
  pictures are public domain or licensed, with credits in the script.
- `engine/`: voice (Supertonic 3, free), original music made in code, animated scenes, sound effects, mix.
- `fonts/`: Anton, Poppins, Baloo 2, Noto Sans Devanagari (SIL Open Font License, texts beside them).
- Rule: words on screen must say what the voice is saying at that moment.
- To test without uploading: Actions > Daily video > Run workflow (dry run is on by default).
