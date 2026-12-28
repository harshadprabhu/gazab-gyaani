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


if __name__ == "__main__":
    unittest.main()
