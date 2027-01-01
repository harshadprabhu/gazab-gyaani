# The recipe: how "Baraat to the Sun" (W42) was made
The owner on 31 December 2026, after seeing it: "This final video is very good ... we shall make such videos." So this is the pattern for every new story.
Copy the PATTERN, never the story, the jokes or the lines. Rules and reasons: `SKILL.md`. Fields of a script: `video/whatif/GUIDE.md`. The script itself: `video/done/W42-baraat-to-the-sun/script.json`, written by `tools/batches/2026-12-31b.py`.

**Mad idea + a joke everybody already knows + true science with sources.**
Mad idea: a wedding procession dances to the Sun. Known joke: Fufaji is angry again. Science: no ground on the Sun, and a probe that really flies past it behind a shield.

## Choose the story: the question and five sentences
0. The what-if question that everybody wants answered: "Agar ..., toh ...?"
1. Who wants what, and why is it mad? (one ordinary Indian situation in an impossible place or time)
2. Which joke does all of India know about it? (angry Fufaji, "bas paanch minute", "khaana laga?", network nahi tha, Mummy's phone, damaad ji)
3. Which true science fact makes it go wrong, and which one saves it or ends it?
4. Which first joke comes back at the end?
5. To whom does the viewer send it? ("Apne naraaz Fufaji ko")
If the five sentences are not funny when told aloud, choose another story. If a ten-year-old does not know after two scenes what it is about, write it again (6k).

**W42 is 1:11 long; since then every video stays under 60 seconds, ending included (owner). So take 7 or 8 of these scenes: join 3 with 4, and leave out 5 or 7.**

## Scene by scene (7 or 8 scenes, at most 56 seconds before the ending)
| Scene | What it does | In W42 |
|---|---|---|
| 1. Hook, 0 to 9 s | **"Agar ..., toh ...?"**, then a character answers with the mad or angry line, laugh at once, then one line that it is true and what it has to do with us | "Shaadi ka card, WhatsApp pe bheja?!" ... "Suraj par?! Cooler toh hai na?!" |
| 2. The start | The known joke, then everybody sets off | "Fufaji naraaz ho gaye! Matlab, shaadi pakki!" |
| 3. First trouble | A habit everybody has hits the first true number | "Bas, paanch minute!" against 34,000 years |
| 4. Worse | Somebody wants to give up; another one uses a funny true fact on him | "Pluto ko list se nikaal diya, wo bhi itna naraaz nahi hua!" |
| 5. Danger | The place itself hits back, on the vainest person | "Haay Raam! Mera makeup!" |
| 6. The real science | One narrator line of five short bits: that it is true, how, front, back | The shield: melting iron in front, a cool room behind |
| 7. The joke on the science | The proud one uses the science for his own comfort, a topper answers | Fufaji with tea behind the shield: "Daamaad hoon!" "Pichhli sadi mein the!" |
| 8. The last blow | The fact nobody thought of, biggest laugh | "Zameen hi nahi hai!" "Toh mandap kahaan lagega?!" |
| 9. End | To whom to send it, and the first joke comes back | "Bhejo! Par, WhatsApp pe nahi!" |
Then the ending with the button of the platform (one video, three copies).

## Numbers of a good script (GitHub checks most of them)
- **The first line is the what-if question, "Agar ..., toh ...?"**, at most 75 letters, shown in the picture at the same moment; the first joke answers it, with a laugh before second 6 (W42 did not have the question yet: do not copy that). The narrator speaks at most half of the parts and only when a character cannot say it.
- 16 to 20 spoken parts, about 800 letters together, each one short sentence or two; the funny word last, a beat before it. Short forms are written letter by letter, "ओ टी पी", not "ओटीपी" (W40: the first joke was heard as "ati bhi"); listen to the first joke yourself, a wrong word there costs the whole video.
- 5 or 6 laughs, one or two big ones; in at least 3 of them the camera shows the face the joke hits (`react`).
- At least 8 effects, 3 match cuts, one `punch`; two spoken words in `about`; at least 2 sources with links; `science` in one sentence.
- 4 to 6 people, all clearly different; things held in a real grip; everybody who sits has a seat.
- A different place, look and first joke than the last three videos.

## From idea to post
1. Five sentences, sources read, `tools/unique.py`. 2. Batch file in `tools/batches/`, `approved: false`. 3. `python3 -I tools/rules.py NAME` and the tests.
4. Pictures of every scene and of every laugh, looked at large. 5. Push: GitHub speaks, mixes, checks, draws and keeps it in stock, one video at a time.
6. `OUTRO=1 bash tools/preview.sh NAME DIR`, then watch AND listen once from start to end with the captions: is every word on screen really spoken?
7. Send `final.mp4` to the owner. 8. Only after a clear yes to that video: `"approved": true` on `main`, then the daily job uploads and posts it at the next time.
