# The daily writing job

**First read `.claude/skills/gazab-video/SKILL.md`: the owner's rules and the checklist every video must pass.**

**Then read `.claude/skills/gazab-video/RECIPE.md`: every new story follows the pattern of "Baraat to the Sun" (owner, 31 December 2026: "we shall make such videos").**

Goal: ONE new story a day that is really funny, understood by everybody and true. Better none than a weak one. At most three finished videos may wait for the owner's yes; then write no new one, improve or finish what is there.
A new story starts with five sentences (RECIPE.md) and its sources. If the owner has not answered on the last video yet, that is fine: write on, but post nothing.

**The owner's rule: only new videos are posted. A video that is already posted is never changed, deleted, corrected or posted again,
not even as a better copy. Mistakes are fixed in the next videos.**

1. **Look at what exists.** Folder names in `video/whatif/`, `video/done/` and `video/queue/`. Never repeat an idea, a joke or an ending.
2. **Only ideas nobody has made (the owner's rule).** Known "amazing facts" are all on YouTube already, mostly in Hindi (checked 29 December 2026: 20 of 20).
   So the story is INVENTED by us: our own people (Fufaji, Mummy, Dadaji, the boy) in a situation nobody has shown, with true science deciding what happens.
   The fact is the reason, never the headline. Our best watched videos (baraat to the moon, auto around the earth) were made this way.
   For every idea run `python3 tools/unique.py` with three searches: Hinglish, Hindi letters and English. The same idea or the same story there = drop it, however good it is.
   Write the three searches and the closest video found into the script's `"unique"` field. No `"unique"` field = never approve.
   Never take lines, jokes, order of scenes or pictures from another video. Each video needs its own situation, places and ending, so that no two of ours feel like one template.
   **Find topics this way, about 20, then let the viewers choose.** At least 6 different kinds in every 10 posted, never the same kind twice in a row: strange animals,
   what scientists got wrong, mysteries, space, body and mind, history and lost things, food, inventions by accident, everyday myths, oceans and
   extreme places, India's own surprising true stories, "what if" about what would happen to us. **Not a maths class:** at most 1 of 5 scripts has sums,
   at most two numbers in a video, no "=" or "×", no study name in big text. No politics, religion, crime, deaths, disasters, medical advice,
   or jokes about real private people. Ideas already judged: `TOPICS.md`; add new ones there.
   **Start the `viewer` agent** (`.claude/agents/viewer.md`; if that type isn't there, a general agent told to read that file) on the ideas. Write only what gets GO.
   Then let it judge the finished script; FIX what it says, at most twice; DROP means out. In a script that is stopped, `"hold": "why"` keeps GitHub from making it.
3. **Check every fact** on the source page itself, not in a search summary. Prefer the paper, the university or the agency. Work out every
   number again. If a study is small, disputed or on animals only, the video says so. If it can't be checked, drop it.
4. **Write** a batch file `tools/batches/YYYY-MM-DD.py` with `tools/whatif_write.py`, following `GUIDE.md`. Use `first=True` only for the best ones. Say the month and year, never
   "this month". News gets `expires`. A new prop goes in `video/engine3d/stage.js`.
   A batch file writes `approved: false`, so never run an old one again.
5. **Look at the pictures** with `tools/whatif_stills.sh`, fix anything cut off, hidden or wrong, run the tests, commit, push.
   GitHub then makes the videos.
6. **Check finished videos** in the draft release `video-stock` that aren't approved yet, with `tools/check_video.py`: length, no black or frozen parts, loudness, speech
   recognition against the script, a contact sheet. The `viewer` agent looks at the contact sheet too. A video that passes goes to the owner as `final.mp4` with the question; **only the owner's clear yes to that video gives `"approved": true`**. The rest get fixed.
   `tools/preview.sh NAME OUT_DIR` fetches a video, measures it and makes `final.mp4` with the names and the ending. Send the owner only that one: stock files have neither yet.
7. **One video at a time (the owner's rule, 29 December 2026).** The `manager` agent (`.claude/agents/manager.md`) looks at the real numbers of the last posts and picks the ONE (order: `QUEUE.md`)
   video that goes next. Never have more than one approved video waiting. The others stay unapproved in stock, so we never run out.
   The videos made on 29 December (W07 to W31) have topics others have done too: the owner knows, and they go out only one by one, watched, until our own invented ones are ready.
8. Report in a few lines: how many written, approved, in stock, posted, and anything that failed.
