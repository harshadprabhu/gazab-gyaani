import datetime, glob, json, os, re, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import pick_whatif as P


class WhatIf(unittest.TestCase):
    def make(self, root, name, **s):
        d = os.path.join(root, name); os.makedirs(d); json.dump(s, open(d + "/script.json", "w")); open(d + "/scene.js", "w").close()

    def test_the_recipe_of_baraat_to_the_sun(self):
        import copy, glob; sys.path.insert(0, "tools"); import rules
        s = json.load(open(glob.glob("video/*/W42-baraat-to-the-sun/script.json")[0], encoding="utf-8")); self.assertEqual(rules.problems(s, "W42-x"), [])
        for word, change in (("first words", lambda s: s["lines"][0]["say"][0].__setitem__(0, "narrator")), ("right after the first joke", lambda s: s["lines"][0].update(fx=[x for x in s["lines"][0]["fx"] if x["on"]])),
                             ("face the joke hits", lambda s: [x.pop("react", 0) for l in s["lines"] for x in l["fx"]]), ("big laughs", lambda s: [x.update({"is": "laughbig"}) for l in s["lines"] for x in l["fx"] if x["is"] == "laugh"])):
            a = copy.deepcopy(s); change(a); self.assertTrue(any(word in p for p in rules.problems(a, "W42-x")), word)

    def test_the_last_word_of_every_line_must_be_heard(self):
        sys.path.insert(0, "video/engine"); from tail import ended
        t = "आगे, लोहा पिघलाने वाली गर्मी। पीछे, कमरे जैसी ठंडक!"
        self.assertFalse(ended(t, "आगे लोहा पिग लाने वाली गर्मी पिच्छे कम्रे जैसी")); self.assertFalse(ended(t, "गर्मी पीछे कमडे जैसी अद")); self.assertTrue(ended(t, "लानेवाली गर्मी पीछे कमडे जैसी तन्दख."))
        self.assertTrue(ended("आठ मिनट लगते हैं!", "आत मिनत लखते है")); self.assertFalse(ended("कूलर तो है ना?!", "")); self.assertTrue(ended("मेरा मेकअप!", "मेरा मेखाब"))

    def test_a_stranger_knows_early_what_the_story_is_about(self):
        import copy; sys.path.insert(0, "tools"); import rules
        s = json.load(open(__import__("glob").glob("video/*/W39-dada-and-the-ghost-bell/script.json")[0], encoding="utf-8")); self.assertEqual(rules.problems(s, "W39-x"), [])
        a = copy.deepcopy(s); a.pop("hold", 0); self.assertEqual(rules.problems(a, "W39-x"), []); a["lines"] += a["lines"][2:5]; self.assertTrue(any("under 60 s" in p for p in rules.problems(a, "W39-x")))
        a = copy.deepcopy(s); a.pop("hold", 0); a["lines"][0]["say"] = a["lines"][0]["say"][1:]; self.assertTrue(any("Agar" in p for p in rules.problems(a, "W39-x")))
        a = copy.deepcopy(s); del a["about"]; self.assertTrue(any("about" in p for p in rules.problems(a, "W39-x")))
        a = copy.deepcopy(s); a["lines"] = a["lines"][2:]; self.assertTrue(any("first two scenes" in p for p in rules.problems(a, "W39-x")))

    def test_nobody_sits_on_nothing_and_the_seat_is_fitted(self):
        import rules
        s = {"lines": [{"id": "a", "cap": "Ek!", "scene": {"cast": [{"as": "dada", "at": [0, 0], "do": "sit"}]}}]}
        self.assertTrue(any("sits on nothing" in x for x in rules.problems(s, "W99-x"))); s["lines"][0]["scene"]["props"] = [{"is": "chair", "at": [0, 0, 0]}]; self.assertFalse(any("sits on nothing" in x for x in rules.problems(s, "W99-x")))
        self.assertIn("seatUnder(s, p, a, l[0]", open(os.path.join(ROOT, "video/engine3d/stage.js"), encoding="utf-8").read())

    def test_only_things_a_hand_can_grip_are_held(self):
        import rules
        self.assertTrue({"cup", "phone", "belan", "jar", "bucket", "tiffin", "microscope"} <= rules.holdable()); self.assertNotIn("umbrella", rules.holdable())
        s = {"lines": [{"id": "a", "cap": "Ek!", "scene": {"cast": [{"as": "dada", "hold": "umbrella"}]}}]}
        self.assertTrue(any("real grip" in x for x in rules.problems(s, "W99-x"))); s["lines"][0]["scene"]["cast"][0]["hold"] = "cup"; self.assertFalse(any("real grip" in x for x in rules.problems(s, "W99-x")))

    def test_a_face_reacts_only_when_it_is_in_the_picture_and_the_public_laughs(self):
        import rules
        s = {"lines": [{"id": "a", "cap": "Ek! | Do!", "say": [["dada", "x"], ["kid", "y"]], "fx": [{"is": "laugh", "on": 1, "after": True, "react": "mummy"}], "scene": {"cast": [{"as": "dada"}, {"as": "kid"}]}}]}
        self.assertTrue(any("cannot react" in x for x in rules.problems(s, "W99-x"))); s["lines"][0]["fx"][0]["react"] = "dada"; self.assertFalse(any("cannot react" in x for x in rules.problems(s, "W99-x")))

    def test_empty_answer_when_deleting_from_stock(self):
        """GitHub once answered with nothing although the file was gone: that must not stop the work, a file still there must"""
        import types
        from unittest import mock
        import stock as K
        bad = types.SimpleNamespace(returncode=1, stderr="unexpected end of JSON input", stdout="")
        with mock.patch.object(K.subprocess, "run", return_value=bad) as r:
            with mock.patch.object(K, "assets", return_value={"other": 2}): K.drop(1, 0)
            self.assertEqual(r.call_count, 1)
            with mock.patch.object(K, "assets", return_value={"x": 1}), self.assertRaises(SystemExit): K.drop(1, 0)

    def test_do_and_dont(self):
        """The owner's rules: every script keeps them, a broken one is found, and GitHub asks before it makes anything."""
        import copy, rules as R
        for p in sorted(glob.glob(ROOT + "/video/whatif/W*/script.json")):
            n = os.path.basename(os.path.dirname(p))
            with self.subTest(n): self.assertEqual(R.problems(json.load(open(p, encoding="utf-8")), n), [])
        l = lambda k: {"id": f"l{k}", "cap": "Ek! | Do!", "say": [["dada", "अगर x, तो?"], ["kid", "y"]], "fx": [{"is": "ting"}, {"is": "laugh", "on": 0, "after": True, "react": "kid"}], "scene": {"cast": [{"as": "dada", "hold": "mala"}, {"as": "kid"}], "match": True, "punch": 0}}
        good = {"science": "x", "about": ["a", "b"], "sources": [{"name": "NASA", "url": "https://nasa.gov"}], "lines": [{**l(k), "hi": "a b"} for k in range(5)]}; self.assertEqual(R.problems(good, "W99"), [])
        def broken(change, word):
            s = copy.deepcopy(good); change(s, s["lines"][0]); got = R.problems(s, "W99-x"); self.assertTrue(any(word in x for x in got), (word, got))
        broken(lambda s, a: a["scene"]["cast"].append({"as": "kid"}), "twice"); broken(lambda s, a: a.update(cap="Ek | Do!"), "caption"); broken(lambda s, a: a["scene"].update(props=[{"is": "mala"}]), "second time")
        broken(lambda s, a: a["fx"].append({"is": "cheer"}), "crowd voices"); broken(lambda s, a: a["fx"].append({"is": "nope"}), "no such sound"); broken(lambda s, a: a["fx"].pop(), "without the public"); broken(lambda s, a: a["fx"][1].pop("after"), "crowd voices"); broken(lambda s, a: s.pop("science"), "science"); broken(lambda s, a: s.pop("sources"), "source")
        stock = open(ROOT + "/.github/workflows/make-stock.yml").read(); fast = open(ROOT + "/.github/workflows/fast-video.yml").read()
        self.assertIn("rules.py pick", stock); self.assertIn("rules.py", fast); self.assertIn("check_video.py\" sound", open(ROOT + "/tools/sound.sh").read())
        for t in (stock, fast): self.assertEqual(t.count("check_video.py picture video.mp4\n"), t.count("stock.py put"))

    def test_sound_effects_and_camera(self):  # the owner's tools must really be used: from W38 on, real effects, a punch on a joke and a match cut in every video
        import glob, sys
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); self.assertIn("effects.py", open(root + "/tools/sound.sh").read())
        for f in sorted(glob.glob(root + "/video/whatif/W*/script.json")):
            s = json.load(open(f)); n = int(os.path.basename(os.path.dirname(f))[1:3])
            for l in s["lines"]:
                parts = len(l.get("say") or [1])
                for x in l.get("fx", []):
                    self.assertTrue(os.path.exists(f"{root}/video/sounds/{x['is']}{1 if x['is'].startswith('laugh') else ''}.ogg"), x["is"]); self.assertLess(x.get("on", 0), parts); self.assertLessEqual(x.get("vol", .4), 1)
                if "punch" in l["scene"]: self.assertLess(l["scene"]["punch"], parts)
            if n < 38: continue
            with self.subTest(f):
                self.assertGreaterEqual(sum(len(l.get("fx", [])) for l in s["lines"]), 8, "sound effects"); self.assertTrue(any("punch" in l["scene"] for l in s["lines"]), "a punch on the best joke"); self.assertGreaterEqual(sum("match" in l["scene"] for l in s["lines"]), 3, "match cuts")

    def test_no_science_source_no_video(self):
        with tempfile.TemporaryDirectory() as r:
            self.make(r, "W01", approved=True, kind="whatif", sources=[]); self.make(r, "W02", approved=True, kind="whatif", sources=[{"name": "NASA", "url": "https://nasa.gov"}])
            self.assertEqual(P.next_folder(r), r + "/W02")

    def test_only_approved_and_in_order(self):
        with tempfile.TemporaryDirectory() as r:
            self.make(r, "W01", approved=False); self.make(r, "W03", approved=True); self.make(r, "W02", approved=True); self.make(r, "W00")
            self.assertTrue(P.next_folder(r).endswith("W02"))

    def test_none_approved(self):
        with tempfile.TemporaryDirectory() as r:
            self.make(r, "W01", approved="yes"); self.assertEqual(P.next_folder(r), "")

    def test_three_a_day_and_one_waiting(self):
        with tempfile.TemporaryDirectory() as r:
            def up(i, h, public=True):
                os.makedirs(f"{r}/done/{i}"); json.dump({"uploaded_at_utc": f"2026-12-28T{h:02}:00"}, open(f"{r}/done/{i}/uploaded.json", "w"))
                if public: open(f"{r}/done/{i}/published.json", "w").write("{}")
            now = datetime.datetime(2026, 12, 28, 7, 59); self.assertTrue(P.due(r, now)); up(1, 1, False); self.assertFalse(P.due(r, now))
            open(f"{r}/done/1/published.json", "w").write("{}"); self.assertTrue(P.due(r, now)); up(2, 2); self.assertTrue(P.due(r, now)); up(3, 3)
            self.assertFalse(P.due(r, now)); self.assertTrue(P.due(r, datetime.datetime(2026, 12, 28, 8, 1)))  # the quota is new at 08:00 UTC in winter

    def test_two_stories_for_each_what_if(self):
        with tempfile.TemporaryDirectory() as r:
            for n, st in (("W1", "whatif"), ("W2", "whatif"), ("W3", "true")):
                os.makedirs(f"{r}/whatif/{n}"); json.dump({"approved": True, "style": st}, open(f"{r}/whatif/{n}/script.json", "w"))
            os.makedirs(r + "/done/W0"); json.dump({"style": "whatif"}, open(r + "/done/W0/script.json", "w")); json.dump({"uploaded_at_utc": "2026"}, open(r + "/done/W0/uploaded.json", "w"))
            self.assertTrue(P.next_folder(r + "/whatif").endswith("W3"))
            for n, e in (("W4", "2999-01-01"), ("W5", "2020-01-01")):  # news goes first; old news never goes
                os.makedirs(f"{r}/whatif/{n}"); json.dump({"approved": True, "style": "true", "expires": e}, open(f"{r}/whatif/{n}/script.json", "w"))
            self.assertTrue(P.next_folder(r + "/whatif").endswith("W4"))
            os.remove(r + "/whatif/W4/script.json"); os.makedirs(r + "/whatif/W6"); json.dump({"approved": True, "style": "true", "first": True}, open(r + "/whatif/W6/script.json", "w"))
            self.assertTrue(P.next_folder(r + "/whatif").endswith("W6"))
            for n in ("A", "B"):  # two stories in a row, then a "what if"
                os.makedirs(r + "/done/" + n); json.dump({"style": "true"}, open(f"{r}/done/{n}/script.json", "w")); json.dump({"uploaded_at_utc": "2027" + n}, open(f"{r}/done/{n}/uploaded.json", "w"))
            self.assertTrue(P.next_folder(r + "/whatif").endswith("W1"))


class AfterMaking(unittest.TestCase):
    def test_every_video_gets_its_post_text(self):  # these steps run after an hour of work, so a mistake here is expensive
        import publish_all, subprocess
        for f in glob.glob(os.path.join(ROOT, "video", "whatif", "*", "script.json")) + glob.glob(os.path.join(ROOT, "video", "queue", "001*", "script.json")):
            t = subprocess.run([sys.executable, os.path.join(ROOT, "video", "engine", "post_text.py"), f], capture_output=True, text=True)
            self.assertEqual(t.returncode, 0, f + t.stderr); self.assertIn("Sources:", t.stdout)
            c = publish_all.captions(json.load(open(f))); self.assertTrue(all(c.values()), f); self.assertLessEqual(len(c["instagram"]), 2200, f)


class Slots(unittest.TestCase):
    def test_slots(self):
        import slots as L
        t = lambda h, m=0: datetime.datetime(2026, 12, 28, h, m)  # UTC; India is 5:30 ahead
        self.assertEqual(L.pick(t(14, 30), set()), ("2026-12-28T19:00", 0))          # 20:00: the 19:00 one is an hour late, post now
        self.assertEqual(L.pick(t(14, 30), {"2026-12-28T19:00"}), ("2026-12-28T21:30", 5400))
        self.assertIsNone(L.pick(t(19), set()))                                       # 00:30 at night: nothing
        self.assertIsNone(L.pick(t(2), set()))                                        # 07:30: 13:00 is too far away
        day, taken = [], set()
        for k in range(24 * 6):
            r = L.pick(t(0) + datetime.timedelta(minutes=10 * k), taken)
            if r and r[0].startswith("2026-12-28") and r[1] == 0: taken.add(r[0]); day.append(r[0])
        self.assertEqual(day, ["2026-12-28T13:00", "2026-12-28T19:00", "2026-12-28T21:30"])


class Stock(unittest.TestCase):
    def test_changed_script_is_made_again(self):
        import stock as K
        with tempfile.TemporaryDirectory() as r:
            os.makedirs(r + "/A"); s = {"lines": [{"hi": "x"}], "approved": False}; w = lambda: json.dump(s, open(r + "/A/script.json", "w"))
            w(); n = K.asset(r + "/A"); self.assertEqual(K.missing({}, r), ["A"]); self.assertEqual(K.missing({n: 1}, r), []); s["hold"] = "no"; w(); self.assertEqual(K.missing({}, r), []); del s["hold"]
            s["approved"] = True; w(); self.assertEqual(K.missing({n: 1}, r), [])  # approving keeps the finished video
            self.assertNotEqual(K.asset(r + "/A", K.STYLE - 1), n); self.assertEqual(K.asset(r + "/A", K.STYLE), n)
            s["lines"][0]["hi"] = "y"; w(); self.assertEqual(K.missing({n: 1}, r), ["A"]); self.assertEqual(K.missing({}, r, {"A"}), [])  # uploaded already: never again

    def test_one_video_at_a_time(self):  # the owner's rule: while the quick way draws a video, the stock makes nothing
        f = open(".github/workflows/make-stock.yml").read(); self.assertIn('ONE_AT_A_TIME: "1"', f); self.assertIn("actions: read", f); self.assertIn("group: make-stock", f)


class Names(unittest.TestCase):
    def test_every_way_to_a_post_puts_our_names_on(self):  # they went missing once when the 3D videos started
        flow = open(".github/workflows/daily-video.yml").read(); stock = open("tools/stock.py").read()
        self.assertIn("handles.sh out/video.mp4", flow); self.assertIn("video/engine3d/handles.sh", stock[stock.index('cmd == "get"'):stock.index('cmd == "clean"')])
        self.assertNotIn("subscribe(t)", open("video/engine3d/player.js").read())  # the story itself carries no button: it goes to all three
        steps = open("video/engine3d/handles.sh").read(); self.assertIn("for P in youtube instagram facebook", steps); self.assertIn("handles-$P.png", steps); self.assertIn("$O/$P/$N.mp4", steps)  # each copy: only its own name and button
        self.assertIn("handles.sh", open("tools/preview.sh").read())  # also what the owner is shown
        for f in ("CLAUDE.md", "video/whatif/DAILY.md", "video/whatif/GUIDE.md"): self.assertIn(".claude/skills/gazab-video/SKILL.md", open(f).read())  # everybody is sent to the owner's rules
        for p in ("youtube", "instagram", "facebook"):
            self.assertTrue(os.path.getsize(f"video/engine/handles-{p}.png") > 5000)
            for i in range(4): self.assertTrue(os.path.getsize(f"video/outro/{p}/{i}.mp4") > 100000)  # the "follow aur subscribe" endings


class Scripts(unittest.TestCase):
    """Every what-if script must be complete, so a bad one is found before the daily job takes it."""
    def test_all(self):
        import glob, re
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        stage = open(root + "/video/engine3d/stage.js").read(); sets = open(root + "/video/engine3d/sets.js").read(); cast = open(root + "/video/engine3d/cast.js").read(); voice = open(root + "/video/engine/voice_fun.py").read()
        props = set(re.findall(r"(?:^  |, |; )(\w+)(?:\(p?\) \{|: p? ?\(?\)? ?=>)", stage[stage.index("const PROPS"):stage.index("// ---------- places")], re.M)) | set(re.findall(r"(?:^  |, )(\w+)(?:\(p?\) \{|: p? ?\(?\)? ?=>)", sets[sets.index("export const props"):sets.index("const SHOPS")], re.M)); titles = set()
        people = cast[cast.index("export const WHO"):]; other = dict(re.findall(r"(\w+): '(\w+)'", re.search(r"const VOICE = \{([^}]*)\}", stage).group(1)))
        for f in sorted(glob.glob(root + "/video/whatif/*/script.json")):
            s = json.load(open(f))
            with self.subTest(f):
                self.assertEqual(s.get("kind"), "whatif"); self.assertIsInstance(s.get("approved"), bool)
                if s["approved"]:  # the owner's rule: funny science stories, sources in every description
                    self.assertTrue(s.get("science"), "say the science fact"); self.assertTrue(s.get("sources"), "a source is needed")
                    for x in s["sources"]: self.assertTrue(x["name"]); self.assertTrue(x["url"].startswith("https://"))
                self.assertLessEqual(len(s["post"]["title"]), 100); self.assertNotIn(s["title"], titles); titles.add(s["title"])
                for l in s["lines"]:
                    self.assertTrue(l["hi"] and l["cap"])
                    self.assertNotRegex(l["hi"], r"[0-9A-Za-z]")
                    for who, *_ in l.get("say", []): self.assertIn(f'"{who}": (', voice)
                    if os.path.exists(os.path.dirname(f) + "/scene.js"): continue
                    c = l["scene"]; self.assertRegex(stage + sets, rf"\n  {c['place']}(\(s|: \(?s)")
                    for p in c.get("props", []): self.assertIn(p["is"], props)
                    for a in c.get("cast", []): self.assertRegex(people, r"\b%s: " % a["as"]); self.assertFalse([k for k in a if k.startswith("say")], "words on screen must be spoken: put them in say")
                    here = {a.get("voice") or a["as"] for a in c.get("cast", [])} | {"driver" for p in c.get("props", []) if p["is"] == "auto"}; here |= {other.get(a) for a in here}
                    for w, *_ in l.get("say", []): self.assertIn(w, here | {"narrator"}, l["id"] + ": this voice is not in the picture")

    def test_join_takes_the_newest_frame_and_misses_none(self):
        import join as J
        base = {p: f"a{p}" for p in range(72)}; again = {p: f"b{p}" for p in range(72)}
        got = J.plan(720, [(None, base), ([(20, 38), (100, 118)], again)]); seq = [(f, i) for f, a, z in got for i in range(a, z)]
        self.assertEqual(len(seq), 720); self.assertEqual([k for k, (f, _) in enumerate(seq) if f[0] == "b"], [*range(20, 38), *range(100, 118)]); self.assertEqual(seq[0], ("a0", 0)); self.assertEqual(seq[719], ("a71", 9))
        cut = J.plan(300, [(J.frames("@24.0@100:200:0,400:450:100"), base), (J.frames("150:300"), again)])  # a shorter video from scenes of a longer one
        seq = [(f, i) for f, a, z in cut for i in range(a, z)]; self.assertEqual((seq[0], seq[99], seq[100], seq[150]), (("a10", 0), ("a19", 9), ("a40", 0), ("b0", 0))); self.assertEqual(len(seq), 300)
        few = J.plan(20, [(J.frames("@24.0/10:154@12:22:0,100:110:10"), {p: f"c{p}" for p in range(72)})]); self.assertEqual((few[0][:2], few[-1][0]), (("c1", 0), "c49"))
        del base[5]
        with self.assertRaises(SystemExit): J.plan(720, [(None, base)])

    def test_the_18_machines_share_all_parts(self):
        import join as J
        got = sorted(x for m in range(18) for x in J.share(2181, str(m))); self.assertEqual([p for p, *_ in got], [*range(72)]); self.assertEqual([f for _, a, z in got for f in range(a, z)], [*range(2181)])
        self.assertEqual([p for p, *_ in J.share(2181, "missing", {p: "" for p in range(72) if p not in (4, 22)})], [4, 22]); self.assertEqual(J.number("p/x-07of72.mp4"), 7)


if __name__ == "__main__":
    unittest.main()
