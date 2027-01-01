---
name: gazab-video
description: How every Gazab Gyani video must be made, checked and posted. Read it FIRST whenever a video, script, animation, voice, title, caption, preview or post for this channel is made, changed, checked or sent to the owner, also for a small change.
---
# Making a Gazab Gyani video

This page holds the owner's rules and the way of working. Details: `video/whatif/GUIDE.md` (every field of a script), `video/whatif/DAILY.md`
(the daily job), `video/whatif/QUEUE.md` (what goes next), `.claude/agents/viewer.md` and `manager.md`. If they disagree, this page wins; then correct the other one.
When the owner gives a new rule or complains, add it here in the same piece of work.

**Every new story is written after `RECIPE.md` (next to this page): the pattern of "Baraat to the Sun", which the owner called very good on 31 December 2026.**

## Do and don't, in short (owner, 31 December 2026: "part of skill and do and dont for git hub as well")
"GitHub" in the last column: GitHub checks it by itself and does not make a video that breaks it. "Look": no machine can see it, so look and listen before the owner gets the video.

| | Do | Don't | Who checks |
|---|---|---|---|
| Story | One true science or history fact makes the story happen; `science` and `sources` in the script | Random stories, lectures, scientists explaining | GitHub: fact and sources are there. Look: is it funny? |
| People | Everybody once, everybody clearly different, crowds by name | The same person twice in a picture, two with the same body in a video | GitHub |
| Hands | Hang loosely, thumbs to the front; talk mostly with one hand | Bent inwards, always in front of the belly | Look, large |
| Sitting | On the seat, back at the backrest, feet on the floor | Legs under the seat, a cushion through the body, sitting on air | GitHub: there is a seat. Engine: it fits. Look: from the side |
| Things | One of each, gripped by closed fingers or standing on something, true size, easy to name | A thing floating near an open hand, a cup as big as a bathtub, a second one beside the hand, lumps | GitHub: only things a hand can really hold (`HOLD`), not twice. Look: every hand with a thing, large |
| Understood by everybody | The first two scenes say what it is about AND the thing in everybody's own life it belongs to ("wireless", "mobile"); `"about": [two spoken words]` in the script | Names, machines or school words ("lehar", "governor") before a stranger knows why he should care | GitHub: both words are spoken in the first two scenes. Look: the stranger test (6k) |
| Captions | Each person's words only while that person speaks; every person's caption ends with . ! or ? | Words of one person on another one's face, words nobody speaks | GitHub: enough endings. Look: the right words with the right person |
| Voice | Ends with the last word, next voice after 0.1 to 0.15 s | Hiss after a word, cut words, long pauses | GitHub: hiss, pauses over 0.8 s, loudness |
| Last word | The last word of every line is heard | A line whose last word is missing although the caption shows it ("kamre jaisi ... thandak", W42) | GitHub: listens for the last word of every line, twice. Look: listen to the whole video once with the captions |
| Effects | At least 8, soft, short, one for a thing that happens | Rough, long or loud ones; `cheer` or `laugh` over somebody's words (only with `"after": true`) | GitHub: number, crowd voices. Look: does one disturb? |
| Laughing public | A real public laughs after every punch line, 5 to 10 times a video: `{"is": "laugh", "on": N, "after": true}` in `fx`, `laughbig` for the two or three best jokes | Laughing over words, the same laugh twice in a row, laughing where nothing is funny | GitHub: every `punch` has its laugh, never over words. Look: is it at the right joke? |
| Movement | Ease out, anticipation, overlap, stagger, at least 3 match cuts, a punch on the best joke | Frozen people, a long fast camera shake (it makes grey double outlines) | GitHub: cuts, punch, frozen or black picture. Look: the moving video |
| Names and ending | Each platform's copy shows only its own name, logo and button, all the time; a character asks to follow and subscribe | Another platform's name, logo, button or link in the picture or the caption; sending or posting the stock copy without a name | GitHub (tests) |
| Posting | One video at a time, sent to the owner in full, posted after a clear yes to that video | Posting without a yes, a file twice, naming a language, advertising AI | Look: ask, then `"approved": true` |

Where GitHub checks: the script before anything is made (`tools/rules.py`), the sound before the drawing (`tools/sound.sh`), the picture before the stock (`tools/check_video.py picture`), both in `make-stock.yml` and `fast-video.yml`.
When the check says no, repair the script or the engine; never switch a check off to get a video through. **A new complaint of the owner becomes a line here and, if a machine can see it, a check in `tools/rules.py` or `tools/check_video.py` with a test, in the same piece of work.**

## The owner's rules (only the owner changes these)
**Idea**
0. **The channel is funny SCIENCE stories** (owner, 30 December 2026, after "Bas Ghar Ke Log" had no science in it: "funny science stories are theme, not any random thing"). No science fact, no video.
   - Every video is built on one true, surprising science fact. The fact is what makes the story happen and what solves it, not a line stuck on at the end: take the fact away and the story must fall apart.
   - **What our reels are (owner, 31 December 2026): information, science facts and history facts, told as a drama or a funny skit, with the reasoning behind them. NOT family reels.** The family is only how we sometimes tell it. When looking for examples, search for that kind (history and science comedy), not for family drama.
   - **Two people fight about the fact, and the fact is the joke** (from reels like ours that went far beyond their channel's size: Yamraj scolds Newton for inventing gravity, carbon and hydrogen as a serial, the months quarrel over their days). So: (1) right after the what-if question (6h) a character speaks, in the quarrel, about the strangest true moment; (2) the place, year and names come after the first laugh; (3) one funny idea runs through the whole story and comes back at the end ("Main deewar hoon?!", W39); (4) "why" is one short comparison plus a joke; (5) the last line names exactly whom to send it to, and it comes from the story's own joke; (6) nothing that is only a lesson.
   - **The formula (owner, 31 December 2026): a mad idea + a joke everybody already knows + real science with its source.** Baraat to the Moon was exactly that.
     *Mad idea*: understood in one second, impossible, from everyday Indian life (a wedding on the Sun). *Known joke*: the kind people have laughed about for ten years, clean and relatable; it is the highlight and comes first
     (Fufaji is always angry, "card WhatsApp pe bheja?!", "bas paanch minute", "khaana kab lagega", "maine toh pehle hi kaha tha", he was a damaad once). Search for such jokes and memes for every new story.
     Take what everybody says, never a comedian's own lines, sketch or character. *Science*: decides what happens and is itself half of a joke (Pluto was thrown off the list and was less angry than Fufaji).
   - A character says the fact out loud in plain words, so a viewer can tell it to a friend. The family, the jokes and the "madder step by step" are how it is told.
   - Write it in the script: `"science": "the fact in one sentence"`, and in `sources` the name and link of every place it was checked (a study, a museum, a university, NASA, ISRO; not only Wikipedia).
   - **The sources stand in the description of every video, on all three platforms** (name and link on YouTube, names on Instagram and Facebook; the posting job adds them from `sources`), with one line that tells the fact.
   - **True history stories belong to the theme too** (owner, 30 December 2026, with a reel on the secret desert test of 1998: "I want to add such historical facts and a little lengthy videos as well"; since 31 December under a minute like all others).
     Recipe, "Dada ke kisse" (`tools/batches/2026-12-30c.py`, W38 to W41): Dada says he was there, the grandchild catches every lie, but the fact itself is true and has science in it.
     A mystery in the first 3 seconds; then two to four tricks or steps, each with its name in big letters; one joke by a character after each; one scene pulls into the next;
     a line at the end that makes people wait for the next story. Not about religion, war dead or a living person. Nobody poor or in service is the fool of a joke: Dada is.
     Write "official", "about" or "as he wrote" where the source does. The fact may be known; the way we tell it must be ours.
   - When an idea is sent to the owner for a yes, the first line is the fact and its source, then the story.
1. Our own, unique idea. Not a known fact retold, not another channel's idea, lines, scenes or jokes. `tools/unique.py` must find nobody who made it.
2. Funny and surprising, not a maths class: at most two numbers (three in a history story), no sums on screen. True science decides what happens, every fact checked at its source.
3. Mixed topics: "what if", strange but true, animals, space, body, food, history. Never the same kind twice in a row.
4. **Every video is under 60 seconds, the ending included, on all three platforms, history stories too** (owner, 31 December 2026: "keep it under a minute all around"; this replaces the older, longer lengths).
   So the story has at most 56 seconds. Take out whole jokes or scenes, never speak faster and never cut the part that tells what it is about (6k). Keep the best joke, the wonder, one line of why, and whom to send it to. GitHub counts.

**Picture**
5. Real 3D, polished: soft light, full backgrounds, close faces. Nothing that looks drawn, flat, stiff or thrown together.
6. Smooth, natural movement. Nobody walks on the spot, slides, floats or just stands and explains. Hands do something (`hold`).
6b. **Five movement rules in every video** (owner, 30 December 2026). The engine does 1 to 4 by itself; check them in the moving clip, and never switch them off:
    1. **Ease out**: nothing stops dead. Camera, things and texts start quickly and settle softly (`out` in `kit.js`).
    2. **Anticipation**: a small dip or step back before every big movement and every first word (`wind`, `BIG`).
    3. **Overlap**: the parts of a body never move together: hips, chest, arms, head, hands last (`lag` in `cast.js`).
    4. **Stagger**: people and things start one after the other, never all at once (`late`; `"pop": true` in a crowd lets them jump in one by one).
    5. **Match cut**: at least two in every video. A cut goes from one shape to the same shape in the same spot: a face to a face, a thing to the same thing in another place.
       In the script: the last speaker of a line and the first of the next (`"match": true`), or `"match": "bhai"` when the narrator speaks first. Plan them while writing the story.
6c. **Nobody appears twice** (owner, 31 December 2026). Never the same person twice in one picture, crowds included, and never two people with the same body in one video (Mummy and `girl`, `bhai` and `sabziwala`, Fufaji and `sardar`, `dabbawala` and `drummer`): they look like twins. In a crowd, name everybody in `who`. `tools/rules.py` stops a script that breaks this.
6d. **Nothing disturbing in the sound** (owner, 31 December 2026: "What is that disturbing noise in between?"). The voice maker went on after the last word with hiss as loud as the voice, in 13 of 24 lines of Dadi on Mars; the check only listened for the words. `video/engine/tail.py` now ends each line after its last real word, and `tools/check_video.py` stops a video with hiss. Before sending a video, also look at the picture of the sound of every line (`tools/sound_picture.py`): after the last word it must be black.
6e. **Captions belong to the speaker.** Nobody's words stay on screen over another face: `capTimes` in `player.js` keeps each voice's words inside its own speaking time. Words and face change in the same picture. While the public laughs the camera stays on the one who made the joke. End each person's caption with . ! or ? so it finds the place.
6f. **Nothing on screen without a reason.** Before a video is drawn, look at test pictures of every scene: no lump, floating or double thing that a viewer can't name. Camera shake only as one short, soft bump.
6g. **The public laughs after every punch line** (owner, 31 December 2026: "add a public laughing sound whenever there are punches"). Like in a sitcom (Friends): people laugh because they hear others laugh, so the laughs must be long enough to laugh along (owner, 31 December 2026: "the laughs should be little longer"). The talk waits 1.7 seconds (2.6 after the best jokes), and people speak again while the last of the laugh fades softly. The laughs are real recordings (CC0, `video/sounds/README.md`).
6h. **Think like a director, a comedy writer and an actor in one** (owner, 31 December 2026):
   - **Every video opens with its what-if question: "Agar ..., toh ...?"** (owner, 31 December 2026: "You have totally forgot the initial line of what if videos"). It opened our best video:
     "Agar ek Indian baraat naachte naachte chaand tak jaaye, toh kitna time lagega?" One mad picture in one short sentence (at most 75 letters, 3 to 4 seconds), and the picture SHOWS it at once
     (the signal rings go through his belly while it is asked). The title asks it too. History stories as well: "Agar signal, kisi ke pet ke aar paar jaaye, toh kya hoga?"
   - **The first joke is the answer to it**: a character says it at once ("Mere pet se, signal jaayega?!"), and the public laughs before second 6.
   - **Setup, silence, punch.** The funny word stands LAST in its sentence. A small silence before it: `"beat": {"1": 0.35}` in the line (seconds before spoken part 1; .3 to .55).
   - **The face the joke hits**: while the public laughs, cut to the person it is about: `"react": "fufaji", "face": "angry"` in the laugh (faces: happy, laugh, scared, angry, sad, shocked, smug, doubt, tired). In 4 to 6 of the laughs.
   - **A topper**: after a good joke one more short line that is funnier ("Main, deewar hoon?!" "Ji sir! Sarkaari deewar!"). The big laugh belongs to the topper, not to both.
   - **Call back**: an early joke returns when nobody expects it (the Governor has just eaten; then the gunpowder goes off: "Maaf karna! Abhi toh, khaana khaaya tha!").
   - At most three big laughs (`laughbig`); the biggest one near the end.
6i. **Whoever holds something really holds it** (owner, 31 December 2026: "it is floating in the video"). The bodies have no finger bones: `fist` in `cast.js` bends the fingers round the thing, as thick as it is measured there, and puts the thumb on its other side; `HOLD` in `stage.js` lists every thing with its true size and the place where it is gripped.
    A cup goes to the lips and tips there (`"do": "drink"`), a bucket and a tiffin hang from their handles, a phone shows its screen to the viewer (`"do": "talk"`; only `"do": "phone"` puts it to the ear, where nobody sees it). A new thing: add it to `HOLD` and look at it large in the hand of a man, a woman and the child, from three sides.
6j. **Whoever sits really sits on the seat** (owner, 31 December 2026: "he's under the chair and the chair is coming out of his body"). `seatUnder` in `stage.js` measures the person in the sitting pose and makes the chair or sofa fit:
    seat exactly under the legs, front edge at the back of the knees, backrest behind the back, feet on the floor. Never place a chair by eye and never raise a person to hit a seat. No sitting without a seat.
    Before a video is drawn, look at every sitting person and every held thing LARGE and **from the side**, not only from the front: the front view hid this fault in all earlier videos.
    A biscuit is held by its edge between fingers and thumb, not laid on the palm. **The ending is part of the video**: look at it as closely as at the rest.
6k. **The stranger test** (owner, 31 December 2026: people who saw the bell video did not know the context; the owner did, being a science student). A viewer who never liked science must be able to say after 10 seconds: "this is about X, and I use X every day".
   - The strange first joke uses a word everybody uses ("Mere pet se, SIGNAL jaayega?!", not "ghanti" or "lehar"). Right after it the topic is named, tied to the viewer's own life ("isi wireless se, aaj aapka mobile chalta hai").
   - Then one funny scene of how life was BEFORE ("taar khatam, toh baat khatam!"), so that the invention means something.
   - One word for one thing from beginning to end, on screen too; at the big moment say what just happened ("Bhoot nahi! Wireless!"). The last line comes from the same topic ("network nahi tha!").
   - Before writing it up, read only the first two scenes and ask: would Mummy, Fufaji and a ten-year-old know what it is about? If one of them does not, write it again.
7. **One video, three copies, each only with the name and logo of its own platform, from the first to the last frame** (owner, 1 January 2027): YouTube @gazabgyani, Instagram @gazab_gyani, Facebook Gazab Gyani.
   Why: Instagram does not recommend reels with logos of other apps (its head, Adam Mosseri: your own logo is fine), Facebook asks to avoid other companies' watermarks and says captions without links do best. YouTube has no such rule.
   The story is drawn, checked and approved once; nothing of a platform is inside it. The captions for Instagram and Facebook name and link no other platform (`tools/publish_all.py`); the YouTube description may.
8. **Every video ends with a character asking to follow and subscribe**, with one button: Subscribe on YouTube, Follow on Instagram and Facebook.
   Both 7 and 8 are added by `video/engine3d/handles.sh`: it makes `video.mp4` (YouTube), `instagram.mp4` and `facebook.mp4`. Stock files do not have them yet: that is right, they are added at upload.

**Sound**
9. Natural, expressive, funny voices, a fitting one for each character (a boy sounds like a boy). Smooth, with no gaps or cut-off words.
   The owner compared our voices (`video/engine/voice_fun.py`) with Maya 2 Native on 29 December 2026 and chose ours. Do not change the voice engine without letting them hear both first.
10. Every line shown on screen is spoken, by the character who says it. No speech bubbles, no missing words.

**Posting**
11. One video at a time, then look at how it did. At most 2 or 3 a day, only at the times in `tools/slots.py`, on all three platforms. **The best video of the day goes out at 19:00 India time** (31 December 2026: studies and our history compared); a second one at 13:00, a third at 21:30.
    A video meant for 19:00 gets `"not_before": "2027-01-01T19:00"` (India time) in its script; without it, it goes out at the next time, for example 13:00. The idea and the watch time decide, not the hour: the same hour gave us our best and our worst. Never more than one approved.
    On 30 December 2026 the owner asked for all three times with three videos: then three are approved, two of a kind never one after the other (`"first": true` puts one ahead; test the order with `pick_whatif.next_folder`).
12. A posted video is not changed (except its hashtags, `retag.yml`, when the owner asks) or posted again, and mistakes are put right in the next one. The owner may have a weak one taken down (29 December 2026: four on YouTube).
   Only when the owner asks, only the videos they mean, and platform by platform: a video can be weak on YouTube and strong on Instagram. Take down = set to private
   (`youtube.yml`, `youtube_update_video`), so nothing is lost; erasing for good needs the owner's word. Never on our own because of low views: some start hours late.
   The topic may come back only as a new story with a new title and new pictures (`W35`, `W36`), never as the same file. Known facts retold do not come back.
13. No language is named in the profile, titles or hashtags. "AI" is not advertised, but where a platform's rules ask for a label it is given.
   Hashtags: only the viral ones in `tools/viral_tags.json`, the same on every post, nothing else (owner, 29 December 2026). They are added at posting, on YouTube also in the title as far as they fit;
   hashtags in a script are ignored. `tools/hot_tags.py` measures which ones the newest booming Shorts carry; look again once a month.
14. Always keep checked videos in stock, so that we never run out.
15. Nothing about the owner, no keys and no view counts in this repository, its logs or commit messages: it is public. Profile, settings and logins are changed only by the owner.
16. Anything that costs money is asked first, with the price.

**Characters**
16b. Owner, 30 December 2026: no new characters in Blender. We use the people of `video/engine3d/cast.js` (`WHO`), and each one is clearly different: skin, hair, face, height, width, clothes.
    Nothing home-made is put on a person (caps, turbans, plaits of balls: "what the hell is that"). Stories are our own and told like Baraat (W01): one ordinary family thing that gets madder step by step, because of a true science fact (rule 0).
17. `CHARACTERS.md` (next to this page) comes before any building: first the sheet, then the build, then every check there. The owner is never sent a character with a known fault (30 December 2026).
18. Our characters are only for us: no model files, character sheets or new building steps in this public repository, its caches or its artifacts.

## The way of working
1. **Idea**: first the science fact and its source (rule 0), then the story it causes: invent it, run `python3 tools/unique.py` in Hinglish, in Hindi letters and in English, then let the `viewer` agent judge. Only GO is written.
2. **Script**: a batch file in `tools/batches/` with `tools/whatif_write.py`, `approved: false`, with `"unique"` and `sources`. The viewer judges the finished script too.
3. **Pictures**: `tools/whatif_stills.sh NAME out.jpg` and really look: anything cut off, hidden, empty, wrong size, wrong light?
4. **Movement**: the five movement rules (6b), one by one, in `tools/clip.sh NAME 0 5 out.mp4` for every new prop, action or place. A still cannot show bad movement.
5. **Tests**: `python3 -I tools/rules.py NAME` (the do and don't), then `python3 -W ignore -m unittest discover -s tests`. Commit, push. GitHub makes the waiting videos **one at a time, 18 machines on that one** (owner, 30 December 2026: "one video at a time"):
   voices, sound, drawing, stock, then it starts the next by itself (`make-stock.yml`). Never several side by side. What goes first: `"first": true`, then by number.
6. **Finished video**: `tools/preview.sh NAME OUT_DIR` fetches it, measures it and makes the three copies with name and ending. Then `tools/check_video.py` (every line heard?), and look at the sheet.
7. **Send the owner `OUT_DIR/final.mp4`** (the YouTube copy; the other two differ only in name and button), never the stock copy: without names and ending it looks wrong to them.
8. **Approve one**, chosen by the `manager` agent. After its time, check that it is public on all three, each with its own name and button only. Then numbers after 2, 24 and 72 hours.

## What runs by itself, and what waits for the owner (31 December 2026: "we make automatic videos using all these skills")
- By itself, every day: one new story after `RECIPE.md` is written and checked, and pushed; GitHub (`make-stock.yml`) checks the rules, speaks, mixes, listens for hiss and for every last word, draws on 18 machines, checks the picture and keeps the video.
- By a person or Claude: the look and the listening from start to end that no machine can do. Then the owner gets the finished video.
- The owner's yes stays: nothing is posted without a clear yes to that very video. After it, uploading and posting on all three platforms run by themselves (`daily-video.yml`, `publish.yml`).

## The quick way: one video in about half an hour (30 December 2026)
`.github/workflows/fast-video.yml` starts when `video/fast.json` is pushed on the work branch. Put `"hold": true` into the script first, or the stock makes the same video a second time.
1. `{"step": "voice", "name": "W37-..."}`: 18 machines speak the lines. Fetch the files of the run, then `video/engine/tight.py`, then `voice_fun.py ... -1 0`: that gives the sound and the exact times.
2. `{"step": "draw", "name", "seconds", "bounds", "said"}`: 18 machines draw it, each four short parts from different places (`tools/piece.sh`), so no machine waits for a slow scene. Meanwhile mix voice, music and effects into `video/fast.m4a` and listen to every line with Whisper.
3. Put it together with `tools/join.py` (a mistake in one place: draw only those frames again with `"only"`; a scene is on screen from 0.18 s after its line starts in `bounds` to 0.18 s after the next one starts, so from frame `ceil((start + .18) * 30)` on (rounded down it is one picture of the scene before); then look at the pictures around both ends), add names and ending with `handles.sh`, look at it, send it to the owner.
4. `{"step": "join", "name", "seconds", "runs"}` keeps exactly that video in stock. A video made shorter: draw only the changed scenes (`"only"`) and take the others from the first drawing with `"seconds"` (its length) and `"moves": [[first, last + 1, new first]]` in that run. After the owner's "approved": script to main with `"approved": true`, `"first": true` and without `"hold"`.
Delete the pieces of a run once they are fetched.

## Tools the owner chose (30 December 2026)
| Tool | What it does for us |
|---|---|
| FFmpeg | cuts, joins, loudness, names and ending |
| Whisper | hears every spoken line again before a video is sent |
| Earshot (MIT) | real sound effects in every video: `"fx"` in the script line, sounds in `video/sounds/` (its README says how to add one), mixed by `video/engine/effects.py`; one for each thing that happens, none without a reason, at least 8 a video, always soft and short (at most 2.5 s): never louder than a voice, no hiss, buzz or howling, no crowd voices (cheer, laugh) while someone speaks. After each joke the public laughs (6g) |
| Remotion (free for up to 3 people) | not used in the videos so far: our own engine draws the titles too. Only for a flat graphic the engine cannot draw |
| Openverse | free pictures and sounds; only CC0 or public domain, note where they come from. Nothing used so far: it limits our searches |
| ShotCraft (Apache 2.0) | made for product adverts, so we take its camera ideas: `"cam": {"shot": "crane", "hold": true}` rises from the faces to the whole place (big arrivals), `"punch": N` in a scene jumps closer on spoken part N (0 is the first): the best joke, 1 to 3 a video |
| MotionMaxxing (Apache 2.0) | measured numbers for movement: things land slowing down and leave speeding up, one bounce at most per picture, neighbours start 1 to 3 pictures apart, never a frozen picture |

The tests stop a script from W38 on without effects, a punch and three match cuts. Never say a tool is used when it is not.

## Before a video is approved or sent: every point must be yes
- [ ] The first line is the "Agar ..., toh ...?" question, and the picture shows it in the first second
- [ ] A second joke before second 10; no explanation before second 20
- [ ] Under 60 seconds with the ending
- [ ] Each copy: only its own name and logo, easy to read on every background, not touching the big text
- [ ] The ending is there: a character asks, one button (its own platform's), nothing covers a face
- [ ] Every caption is spoken, by the right voice; no pause over about 0.35 seconds that is not a joke
- [ ] Loudness about -14 LUFS, peak under -1 dB, 1080 x 1920, 30 frames a second, no missing, black or frozen frames
- [ ] Faces visible, nothing cut off at the edges, no character through another or through a thing
- [ ] Every fact has a source; our own guesses say so
- [ ] Different kind, place, joke and ending than the last video
- [ ] Title: the strange thing in the first 40 letters, true. Caption: a joke or question first, one question to answer, "send this to ..."

## Mistakes already made (do not repeat)
| What went wrong | What to do |
|---|---|
| Names missing in a post and in previews | They are added only by `handles.sh`; a test checks that both ways to a post use it. Previews: `tools/preview.sh` |
| All three names, logos and buttons in every copy, YouTube and Instagram links in the Facebook caption: that can cost reach on Instagram and Facebook (owner found it, 1 January 2027) | One copy for each platform (rule 7); tests check it |
| Names were thin white text, lost on light walls | Dark band and bold letters: `tools/handles_png.py` |
| Lines on screen that nobody spoke | What a character says goes in `say`, never only in `big` or `cap` |
| Buttons over the heads | The camera goes close to whoever speaks; `"gaze": -0.02` in a scene puts that face lower |
| A few frames missing after a part of the drawing ran out of memory: lips late | Count the frames; draw at most 4 parts at once |
| "Night" rooms bright, deep sea like the moon, fur like a hedgehog | `"dark": true`; look at the stills beside a real photo |
| One video took over two hours: a machine that got a whole forest scene ran out of time (W38) | Every machine draws four short parts from different places; one picture uses one processor, so four are drawn at once. Big scenes need about 3 GB each: never more than four |
| The Governor sat inside his chair: the cushion came out at his waist (W39 and every chair before it) | The seat is fitted to the person (6j); side view before drawing |
| Things floated beside open hands, the tea cup was 30 cm high (all videos up to W39) | The hand closes round the thing (6i) |
| A cup or bucket stuck to a waving wrist (W38) | Whoever holds something keeps that arm quiet (`grip` in `cast.js`), only the free hand moves; look at every held thing large, also in movement |
| Steam covered the hero's face (W41, W34) | Nobody stands behind steam, smoke or fire: put the pot to one side and the person on the other, and look at that scene large |
| Everybody's hands were turned the wrong way, bent at the wrist and always in front of the belly (all videos up to W41) | The hands are now measured on each body (`PAWS` in `cast.js`). Standing: arms hang loosely, thumbs to the front, fingers a little bent. Talking: a new gesture every one to two seconds, mostly one hand (`SAY`). Listening: the arms rest. A thing sits in the fist, the right way up. In every new video look at the hands LARGE, of each person: standing, talking, holding. A new body goes through the same look first |
| An old script of the same name on `main` replaced a finished video in the stock (W34) | While a new version is on a work branch, the copy on `main` has `"hold": true` |
| A changed engine did not remake a video in stock | Stock looks only at the script: raise `"take"` in its `voice` |
| A post on YouTube but not on Instagram and Facebook | Check all three after each time; 0 to 5 views is a delivery problem, not a bad video |
| Videos called failures after one day and removed | Judge a Short only after 7 days: some start hours late. A removed video can no longer be examined ("Shown in feed", "Viewed vs. swiped away"). Say this to the owner before removing anything |
| Views shoot up, then stop near one level | YouTube shows a Short to a small test group and widens only if enough of them watch instead of swiping. So work on second 1 and on watching to the end; the hour of the day and hashtags do not repair it. Never post the same file again after removing it: it can count as spam |
| A lesson between second 5 and 20: on YouTube about half of the viewers left there, although nearly all were still there at second 5 (Banana, Venus) | The second joke comes before second 10, and up to second 20 something happens in every line. The explanation comes later and is one line long |
| Asking the owner for numbers we can read | `numbers.yml` gives views, engaged views (who stayed), watch time and the second where people leave. YouTube is 2 to 3 days late with them: wait and read, do not send the owner to Studio |
| Owner, 30 December 2026, after W32: "no good storyline, the researchers are boring, not funny at all" | No scientist, lab, study or explanation scene. One person wants one thing, it goes wrong three times, each time worse, and the last line turns it round. If the story is not funny when told in five plain sentences, it is not made. The owner picks the story first |
| Owner, 30 December 2026: "I hated the characters": not like modern desi parents or kids | A new desi family, designed first as pictures; no model is built and no video made before the owner likes the pictures. Feelings, eyes and lip shapes in every scene; the story like a comic: a bang at the start and at the end |
| Owner, 30 December 2026: a blouse in loose pieces looks "torn", a stiff saree is not a saree | Clothes are whole garments in matching colours; a saree is real moving cloth (`video/blender/`, free). She must look like an Indian parent: saree, long plait, bindi, mangalsutra, bangles, jhumkas. The owner has no strong computer, so no Unreal; Blender Studio rigs are CC-BY: credit them in the description |
| Owner, 30 December 2026: a beard down to the chest and up to the ears, all people alike, a man's shirt like a woman's: "are you doing any testing?" | Only small front pictures had been looked at. From the back every head had a hole. Build by `CHARACTERS.md`, look large and from all sides, and send nothing that fails |
| Looking for one hidden fault behind near-zero Shorts | W02 and W06 were made, tagged and uploaded in the same way; one was hardly shown, the other was shown normally. Check blocks and settings once (`numbers.yml`, `limits`), then work on the opening and on watch time |
| A giant mala hung in the sky while the spy held the same one, a second prayer wheel floated beside the first (W41) | One of each thing: larger in the hand (`holdSize`) and the person closer, not a second one in `props` |
| A grey double outline around Mummy: the camera shook fast through the whole scene (W38) | One short soft shake (`player.js`) |
| The boy's question stood on Dada's face (W38) | Captions follow the speaker (6e) |
| "Thandak" was missing at 0:46 in Baraat to the Sun; the owner heard it, not I. The tool against hiss took the badly heard last word for noise, and "speech 0.76" looks at the whole, not at each line | `tail.py` cuts nothing when it did not hear the last word, the voice maker says such a line again, and `check_video.py sound` stops the video. A voice line put right later: only that scene's sound is mixed again and joined softly, the drawing stays |
| People who saw the bell video (W39) did not understand it: the word "wireless" was never said, the phone came only in the second minute | The stranger test (6k), `about` in the script, GitHub checks it |
| The voices of Baraat (W42) were made a second time after it was uploaded, next to the bell video: the work branch still had its script | `tools/stock.py` leaves out every video that main has uploaded, and makes nothing while the quick way is at work. One video at a time |
| The bell story (W39) took 1:43: "a little lengthy" | Under 60 seconds: 8 scenes, 18 spoken parts, about 800 letters, 5 laughs (`tools/batches/2026-12-31d.py` shows what was taken out) |
| The "Agar ... toh?" question of the first videos got lost from W13 on | It is the first line of every video (6h); GitHub checks it |
| Dada's cap hid his face just in the best joke (W40, first version: `look` and `no` turn or bend the head) | At every joke the face of the speaker is seen from the front: `stand`, then `talk`. Look at the picture of every joke AND of its last word. A flying thing must leave the picture, never stop in the air |
| Known facts retold: hundreds of the same videos exist | Invent the situation; the fact is only the reason |

## Changing the names or the ending
Names: `HANDLES` in `video/engine/watermark.py`, then `python3 tools/handles_png.py`. Ending: `tools/batches/outro.py`, `video/engine3d/make3d.sh`, `tools/cut_outro.sh`, once for each platform (`video/outro/youtube`, `instagram`, `facebook`).
There are four endings (Fufaji, Mummy, the boy, Dadi); each video gets one of them by its own content. Look at the result on a light and on a dark video.
