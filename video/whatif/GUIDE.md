# How to write a "what if" video

The owner's rules and the checklist are in `.claude/skills/gazab-video/SKILL.md`. Read that first.

One video = one folder here with one `script.json`. No code is needed: GitHub makes the voices, the 3D animation,
the music and the text on screen from it. Copy the newest folder and change it.

`Daily video` takes the first folder (by name) with `"approved": true`, makes it and uploads it, only one approved at a time,
and `Publish job` makes them public at 3 fixed times a day (`tools/slots.py`), on all three platforms together.
True stories carry `"style": "true"`; write one only if nobody has told it. `"first": true` puts a script ahead of the others. `Make videos for stock` makes every video here ahead of time, approved or not, and keeps it in the draft release
"Videos in stock" (Releases page; only people who can edit the repository see it). Watch it there, then approve it.
A changed script is made again. To have one video made again without changing it, raise `"take"` in its `voice`.

## What viewers want (from `.claude/agents/viewer.md`)
1. Second 1 shows the impossible thing already happening, not a question over an empty road.
2. One question, answered in the last third, then at most two more lines.
3. Show it, don't count it: at most two numbers in a video.
4. Somebody wants something and does it with their hands (`hold`). Faces close, something always moving. Nobody just stands and explains.
5. End on a line for one certain person: "ye us dost ko bhejo jo ...". Never the same ending twice in a row.
Do not write "follow" or "subscribe" in a script: a 3 to 4 second ending where one of our characters asks for it is put behind every video at upload (`video/engine3d/handles.sh`, `video/outro`).
Length: under 60 seconds with the ending (owner, 31 December 2026).

## Our own idea, always
The situation is invented by us and passes `tools/unique.py` (see `DAILY.md`, step 2). A known fact retold is not enough, even with new pictures.

## The story (7 to 9 lines, at most 56 seconds before the ending)
1. Hook in the first 2 seconds: something impossible already happening in everyday Indian life.
2. What it leads to, shown and not counted: at most two numbers in the whole video. Real numbers, with a link in `sources`; our own guesses say so in `notes`.
3. "Pehli dikkat": it goes wrong. Then again, worse. The joke comes from real people: Mummy, Fufaji, auto driver.
4. A twist: the thing everybody forgot.
5. End on a new question that people can answer in the comments.

## Rarely: a scientist's wrong guess, a mystery, an accident (7 to 9 lines, at most 56 seconds)
Only when `tools/unique.py` finds nobody who told it. Few numbers, no sums. Newest examples: `W25` to `W31`.
1. Hook: the strangest true sentence of the story ("Scientists ko space se signal mila. Wo kisi ka lunch nikla!").
2. What everybody believed, played seriously by a character.
3. The clue that didn't fit. Then the test, the accident or the person who found out.
4. The answer in one line, with a reaction. Then one more thing that is even stranger.
5. What is still unknown or not sure. A legend is called a legend, or left out.
6. A last line that brings it home: Mummy, the balcony, the school teacher, or a question for the comments.
Show the thing itself big in the picture (the animal, the machine). A new place at least every second line.

## Another kind: a true story ("bad news" videos, at most 56 seconds)
Built on one real experiment or event that proves an everyday habit wrong. Mix these with the impossible questions.
1. Speak to the viewer's habit, then "aapke liye ek buri khabar hai!"
2. The rule everybody believes, and why it sounds right.
3. "Lekin": something odd that people noticed.
4. The experiment: which country, how many people or cars. Real names and numbers only.
5. The result, one big number, old way against new way on screen.
6. "Kyun?" One simple reason, shown close up.
7. "Haan, ...": when it is not true. Never leave this out.
8. A last line that turns it back on the viewer, as a joke.
Read the study itself, not a website about it. Famous stories are often unproven (the airport that made people walk to their
bags is one): leave those out. Put the source on screen in `notes` with the result, and its link in `sources`.

Never: a copied script or idea (search YouTube first), jokes about religion, caste, politics, looks or real living people,
and no numbers without a source or a sum. Two videos in a row should not use the same places or the same joke.

## A line
`id`, `hi` (what is said, in Hindi letters, numbers as words), `cap` (the same in Hinglish, pieces split by `|`),
`pops` (seconds of the pop sounds), `after` (extra silence for a joke), `mute` (music stops), `scene`.
For several voices use `say`: `[["narrator","भैया बोलेंगे।"],["driver","मीटर ख़राब है!"]]`.
`dadi` speaks with the voice `aunty` (write "aunty" in `say`); when Aunty herself speaks in the same video, give her `"voice": "scientist"` and write "scientist" in `say`.
Voices: narrator, driver, uncle, mummy, aunty, boy, girl, kid, dada, fufaji, scientist.

## A scene (`at`, `when`, `end`, `done` are parts of the line: 0 = start, 1 = end)
- `place`: town, road, field, forest, pahaad (dry high plain with snow mountains), ghat (wooden landing stage by the water), mela (fairground), stadium, room, sea (people stand on the water!), underwater, sky, space, moon (`"mars": true` for Mars). `time`: day, dusk, night.
  A room has a `look`: home, kitchen, shop, lab, class, study (old times), bedroom. Without it, it is guessed from what stands in the room.
- `cast`: `{"as": "mummy", "at": [x, z], "do": "talk", "angry": true, "face": 30}`
  - There are no speech bubbles. Anything a character says goes in `say` of the line, so it is really spoken; that character must be in `cast`,
    and the camera goes close to whoever is speaking. Every character should speak at least once in a video.
  - a person can speak with another voice: `"voice": "driver"` (the cop, when Fufaji speaks too)
  - as: uncle, aunty, mummy, boy, girl, kid, driver, dabbawala, sabziwala, fufaji, dada, dadi, chef, scientist (a woman), cop, batsman, sardar, drummer, kisaan, bhai
    `sardar` is not used in new stories until we have a proper pagri. dabbawala and drummer share one body, so do sabziwala, bhai and batsman, also girl and mummy (a daughter), fufaji and sardar: only one of each group speaks in a video, girl and mummy excepted
  - do: stand, walk, bhangra, clap, nagin, jump, point, shock, sulk (sits on a chair or sofa, else folds arms), sleep, ride, dhol, look, talk, phone, arms, no, yes, tired, cry, cheer, angry, give,
    show, eat, drink, drive, sit, sitTalk, nod, floor, strut, carry, run, sprint, push, fall, faint, hit (gets hit and falls), throw, pick, work, water, dig, chop, float, swim,
    fly, flip, zombie, crawl. `then`: `{"at": 0.5, "do": "bhangra"}`
  - `hold`: a thing in the hand: `"hold": "bat"` (also phone, cup, belan, broom, biscuit, dhaniya, jar, flask, bucket, tiffin, mala, chakri, ball, cooker, microscope; the list is `HOLD` in `stage.js`, nothing else can be held); `"left": true` for the other hand
  - `voice`: another voice for this character (`"as": "bhai", "voice": "uncle"`: a young Papa); `batEars`: true
- `crowd`: `{"n": 12, "do": "bhangra", "z": -2, "wide": 4}`
  `"who": ["girl", "cop"]` who they are (name as many different ones as `n`, so nobody appears twice), `"pop": true` they jump in one after the other, `"x"`, `"slant"`, `"gap"` for a queue (`"wide": 1`)
- `match`: a match cut, at least two in every video. `true`: the first speaker's face starts just where the last speaker's face was. `"bhai"`: his face starts there although the narrator speaks, then the camera glides back
- `props`: `{"is": "auto", "at": [x, y, z], "to": [x, y, z], "size": 1, "move": "bob"}`
  - is: auto, truck, car, cycle, train, tiffin, rocket, lift, tower, minar, roti, tawa, fire, cooker (`"off": true` no steam, `"crush": true`), belan, dhaniya, thela, ball, bat,
    light, signal, clock, sign, phone, globe, moonball, mars, sun, iss, horse, cow, waves, coin, note, stack, ring, cabin, plane, broom, monkey, thali, quasar, sofa, chair, bed, boat, tent,
    bus, scooter, bike, dog, donkey, crow, fridge, crate, alarm, tree, palm, house, farm, shop, hay, oven, table, mountains, cup, biscuit, fan, trolley, counter, umbrella, sat, cat, parrot, bucket, bags, rain, drop, pony, platypus, stork (`"arrow": true`), pigeon, eel, dish (radio telescope, `"turn": true`),
    microwave (`"open": 0.5`), flask, microscope, desk, bench, scissors, tongue (`"map": true`), jar (of pickle), aam (mango slices on a cloth, or on a table with `"high": 0.92`, `"boil"`, `"frost"`), landline (old dial telephone with its wire, on its own small table), mala (prayer beads), chakri (prayer wheel), baraf (ice blocks, `n`, `cols`, `burada` for sawdust, `melt`), jahaz (sailing ship), ghanti (big bell, `ring`), dabba (cardboard parcel, `text`), chitthi (letters, `n`, `bag`), biplane (old plane), jail (wall with a gate, `text`), dhaal (heat shield of a spacecraft, `r`), dhamaka (bang with smoke, `from`), yantra (old radio machine, `on`), kambal (furry blanket), patanga (moth), chulha (hot spring on the sea floor, `"pot": true`), chamgadar (bat), lander (Mars lander), dhool (blowing dust), spear (`ring` is a circle of cars in a jam)
  - list: a paper list of names that rolls out over the ground towards the camera, `"l"` how long, `"from"` how much is out at the start (0 to 1)
  - diary: a page with six days crossed out and one left, `"day": "SUNDAY"`, `"bad": true` = red. `"faces": false` in a scene: the camera does not go close to the speaker (when a thing must stay in the picture)
  - cow with a broom in its mouth: `"jhaadu": "back"` (scratches its back), `"belly"`, `"both"` (one after the other) or `"hold"`
  - animals move by themselves; `do`: eat, yes, no, sing, dance, jump, run
  - move: fall, grow, swell, bob, spin, roll, flip, shake
- `cam`: `{"shot": "push", "d": 8, "on": [x, y, z]}`; shot: front, low, side, pull, push, orbit, top, close, up
- `big`: big text, at most two: `{"text": "42 DIN", "at": 0.5}`. `notes`: small text. `confetti`, `shake`: true.
- `dark`: true = lights off, moonlight only (rooms); under water: the deep sea.
- `music`: `{"tune": 1}` to 4.
