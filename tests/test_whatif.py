import datetime, json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import pick_whatif as P


class WhatIf(unittest.TestCase):
    def make(self, root, name, **s):
        d = os.path.join(root, name); os.makedirs(d); json.dump(s, open(d + "/script.json", "w")); open(d + "/scene.js", "w").close()

    def test_only_approved_and_in_order(self):
        with tempfile.TemporaryDirectory() as r:
            self.make(r, "W01", approved=False); self.make(r, "W03", approved=True); self.make(r, "W02", approved=True); self.make(r, "W00")
            self.assertTrue(P.next_folder(r).endswith("W02"))

    def test_none_approved(self):
        with tempfile.TemporaryDirectory() as r:
            self.make(r, "W01", approved="yes"); self.assertEqual(P.next_folder(r), "")

    def test_five_a_day_three_hours_apart(self):
        with tempfile.TemporaryDirectory() as r:
            for i, h in enumerate((1, 4, 7, 10)):
                os.makedirs(f"{r}/done/{i}"); json.dump({"uploaded_at_utc": f"2026-12-28T{h:02}:00"}, open(f"{r}/done/{i}/uploaded.json", "w"))
            self.assertFalse(P.due(r, datetime.datetime(2026, 12, 28, 12))); self.assertTrue(P.due(r, datetime.datetime(2026, 12, 28, 13)))
            os.makedirs(r + "/done/5"); json.dump({"uploaded_at_utc": "2026-12-28T13:00"}, open(r + "/done/5/uploaded.json", "w"))
            self.assertFalse(P.due(r, datetime.datetime(2026, 12, 28, 20))); self.assertTrue(P.due(r, datetime.datetime(2026, 12, 29, 1, 30)))




class Stock(unittest.TestCase):
    def test_changed_script_is_made_again(self):
        import stock as K
        with tempfile.TemporaryDirectory() as r:
            os.makedirs(r + "/A"); s = {"lines": [{"hi": "x"}], "approved": False}; w = lambda: json.dump(s, open(r + "/A/script.json", "w"))
            w(); n = K.asset(r + "/A"); self.assertEqual(K.missing({}, r), ["A"]); self.assertEqual(K.missing({n: 1}, r), [])
            s["approved"] = True; w(); self.assertEqual(K.missing({n: 1}, r), [])  # approving keeps the finished video
            s["lines"][0]["hi"] = "y"; w(); self.assertEqual(K.missing({n: 1}, r), ["A"])


class Scripts(unittest.TestCase):
    """Every what-if script must be complete, so a bad one is found before the daily job takes it."""
    def test_all(self):
        import glob, re
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        stage = open(root + "/video/engine3d/stage.js").read(); voice = open(root + "/video/engine/voice_fun.py").read()
        props = set(re.findall(r"(?:^  |, |; )(\w+)(?:\(p?\) \{|: p? ?\(?\)? ?=>)", stage[stage.index("const PROPS"):stage.index("// ---------- places")], re.M)); titles = set()
        for f in sorted(glob.glob(root + "/video/whatif/*/script.json")):
            s = json.load(open(f))
            with self.subTest(f):
                self.assertEqual(s.get("kind"), "whatif"); self.assertIsInstance(s.get("approved"), bool)
                self.assertLessEqual(len(s["post"]["title"]), 100); self.assertNotIn(s["title"], titles); titles.add(s["title"])
                for l in s["lines"]:
                    self.assertTrue(l["hi"] and l["cap"])
                    self.assertNotRegex(l["hi"], r"[0-9A-Za-z]")
                    for who, *_ in l.get("say", []): self.assertIn(f'"{who}": (', voice)
                    if os.path.exists(os.path.dirname(f) + "/scene.js"): continue
                    c = l["scene"]; self.assertIn(f"\n  {c['place']}(s", stage)
                    for p in c.get("props", []): self.assertIn(p["is"], props)
                    for a in c.get("cast", []): self.assertRegex(stage, r"\b%s: \{ kurta" % a["as"])


if __name__ == "__main__":
    unittest.main()
