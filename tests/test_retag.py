import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import retag


class Retag(unittest.TestCase):
    def test_only_hashtags_change(self):
        self.assertEqual(retag.new_title("Mummy 🦇 #shorts", ["#shorts", "#viral"]), "Mummy 🦇 #shorts #viral")
        self.assertEqual(retag.new_text("a #1 joke\n\nlinks\n\n#Old #GazabGyani\n", ["#viral"]), "a #1 joke\n\nlinks\n\n#viral")
        self.assertEqual(retag.new_text("no tags", ["#viral"]), "no tags\n\n#viral")
