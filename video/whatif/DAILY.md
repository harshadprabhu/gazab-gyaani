# The daily writing job

Goal: 10 new scripts a day while 5 are posted, so the stock grows by about 5 a day.

**The owner's rule: only new videos are posted. A video that is already posted is never changed, deleted, corrected or posted again,
not even as a better copy. Mistakes are fixed in the next videos.**

1. **Look at what exists.** Folder names in `video/whatif/`, `video/done/` and `video/queue/`. Never repeat an idea, a joke or an ending.
2. **Find topics.** About 3 from new research or safe current events (space, animals, weather records, sport numbers, festivals, inventions)
   and 7 that never get old. No politics, religion, crime, deaths, disasters, medical advice, or jokes about real private people.
   Search YouTube for each idea; drop it if the same video already exists.
   **At least 8 of the 10 are stories, not sums** (`style: "true"`): what scientists once believed and how they found out they were wrong,
   lucky accidents, mysteries nobody has solved, strange animals, odd inventions, everyday myths, new findings. At most one number on
   screen in most lines, and none that needs a calculation. At most 2 of the 10 are "what if" videos with sums.
   Models to follow: `W25-birds-went-to-moon`, `W26-aliens-in-the-microwave`, `W28-horse-who-did-maths`.
3. **Check every fact** on the source page itself, not in a search summary. Prefer the paper, the university or the agency. Work out every
   number again. If a study is small, disputed or on animals only, the video says so. If it can't be checked, drop it.
4. **Write** a batch file `tools/batches/YYYY-MM-DD.py` with `tools/whatif_write.py`, following `GUIDE.md`. Use `first=True` only for the best ones. Say the month and year, never
   "this month". News gets `expires`. A new prop goes in `video/engine3d/stage.js`.
   A batch file writes `approved: false`, so never run an old one again.
5. **Look at the pictures** with `tools/whatif_stills.sh`, fix anything cut off, hidden or wrong, run the tests, commit, push.
   GitHub then makes the videos.
6. **Check finished videos** in the draft release `video-stock` that aren't approved yet, with `tools/check_video.py`: length, no black or frozen parts, loudness, speech
   recognition against the script, a contact sheet. Only a video that passes gets `"approved": true`; the rest get fixed.
7. Report in a few lines: how many written, approved, in stock, posted, and anything that failed.
