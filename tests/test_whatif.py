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

    def test_one_a_day(self):
        with tempfile.TemporaryDirectory() as r:
            os.makedirs(r + "/done/a"); json.dump({"uploaded_at_utc": "2026-12-28T08:00"}, open(r + "/done/a/uploaded.json", "w"))
            self.assertFalse(P.due(r, datetime.datetime(2026, 12, 28, 13))); self.assertTrue(P.due(r, datetime.datetime(2026, 12, 29, 7, 40)))


if __name__ == "__main__":
    unittest.main()
