"""Offline checks for the publishing rules (nothing is sent). Run: python3 -m unittest discover tests"""
import contextlib, io, json, os, sys, tempfile, unittest, urllib.error
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "tools"), os.path.join(ROOT, "video", "engine")]
import english, igpost, publish_all, punch  # noqa: E402

SCRIPT = {"post": {"title": "T", "description": "d", "hashtags": []}, "post_hi": {"title": "H", "description": "h", "hashtags": []}}


class Publish(unittest.TestCase):
    def setUp(self):
        self.old, self.tmp = os.getcwd(), tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)
        for d in ("done/001-a", "done_long/L01"):
            os.makedirs(f"video/{d}")
            json.dump(SCRIPT, open(f"video/{d}/script.json", "w"))
            json.dump({"video_id": "x"}, open(f"video/{d}/uploaded.json", "w"))
        os.makedirs("ready/ready")
        open("ready/ready/001-a.mp4", "w").close()
        self.yt = mock.patch.object(publish_all, "yt_public", return_value={"ok": True}).start()
        self.up = mock.patch.object(igpost, "upload", return_value="c").start()
        self.pub = mock.patch.object(igpost, "ig_publish", return_value=("1", None)).start()
        self.fb = mock.patch.object(igpost, "fb_reel", return_value={"url": "u", "kind": "reel"}).start()
        mock.patch.dict(os.environ, {"AUTO_PUBLISH": "true", "RUNNER_TEMP": self.tmp.name, "SLOT": "2026-12-28T19:30"}).start()

    def tearDown(self):
        mock.patch.stopall(); os.chdir(self.old); self.tmp.cleanup()

    def run_auto(self, args=("auto",)):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            try: publish_all.main(list(args))
            except SystemExit as e: return out.getvalue() + str(e)
        return out.getvalue()

    def record(self): return json.load(open("video/done/001-a/published.json"))

    def test_only_viral_hashtags(self):
        s = {"title": "T #shorts", "description": "d", "hashtags": ["#Cow", "#GazabGyani"]}
        c = publish_all.captions({"post": s, "post_hi": s, "sources": []})
        for k, w in (("youtube_description", "youtube"), ("instagram", "social"), ("facebook", "social")):
            self.assertTrue(c[k].endswith(" ".join(publish_all.VIRAL[w]))); self.assertNotIn("#Cow", c[k]); self.assertNotIn("#GazabGyani", c[k])
            self.assertLessEqual(len(publish_all.VIRAL[w]), 5)

    def test_viral_hashtags_in_the_title(self):
        t = publish_all.yt_title({"kind": "whatif", "post": {"title": "Mummy 🦇 #shorts"}}); self.assertEqual(t, "Mummy 🦇 " + " ".join(publish_all.VIRAL["youtube"]))
        t = publish_all.yt_title({"kind": "whatif", "post": {"title": "x" * 80 + " #shorts"}}); self.assertLessEqual(len(t), 100); self.assertTrue(t.endswith("#shorts #viral"))

    def test_each_platform_gets_its_own_copy(self):  # owner, 1 January 2027: no other platform's name in the video or the caption
        os.remove("ready/ready/001-a.mp4"); open("ready/ready/001-a.instagram.mp4", "w").close(); self.run_auto(); self.up.assert_not_called()  # one copy is missing: wait
        open("ready/ready/001-a.facebook.mp4", "w").close(); urls = []
        self.up.side_effect = self.fb.side_effect = lambda v, t: urls.append((os.path.basename(v), os.environ["GG_VIDEO_URL"].rsplit("/", 1)[1])) or {"url": "u", "kind": "reel"}
        self.run_auto(); self.assertEqual(urls, [("001-a.instagram.mp4",) * 2, ("001-a.facebook.mp4",) * 2])

    def test_captions_name_no_other_platform(self):
        c = publish_all.captions(SCRIPT)
        for k, others in (("instagram", ("youtube", "facebook", "http")), ("facebook", ("youtube", "instagram", "http"))):
            for o in others: self.assertNotIn(o, c[k].lower())

    def test_off_does_nothing(self):
        with mock.patch.dict(os.environ, {"AUTO_PUBLISH": ""}): self.run_auto()
        self.yt.assert_not_called()

    def test_short_everywhere_long_youtube_only_and_never_twice(self):
        self.run_auto(); self.run_auto()
        self.assertEqual((self.yt.call_count, self.pub.call_count, self.fb.call_count), (2, 1, 1))

    def test_held_video_is_not_posted(self):
        for d in ("video/done", "video/done_long"):
            for n in os.listdir(d) if os.path.isdir(d) else []:
                p = f"{d}/{n}/script.json"; x = json.load(open(p)); x["hold"] = "no"; json.dump(x, open(p, "w"))
        self.assertIn("no new videos", self.run_auto()); self.yt.assert_not_called(); self.pub.assert_not_called(); self.fb.assert_not_called()

    def test_the_time_the_owner_chose(self):  # approved for 19:00: not at 13:00 of the same day, but at 19:00
        for d in ("done/001-a", "done_long/L01"):
            json.dump({**SCRIPT, "not_before": "2026-12-28T19:00"}, open(f"video/{d}/script.json", "w"))
        with mock.patch.dict(os.environ, {"SLOT": "2026-12-28T13:00"}): self.assertIn("no new videos", self.run_auto())
        self.yt.assert_not_called(); self.fb.assert_not_called()
        with mock.patch.dict(os.environ, {"SLOT": "2026-12-28T19:00"}): self.run_auto()
        self.assertEqual(self.record()["slot"], "2026-12-28T19:00")

    def test_one_new_video_per_slot_and_none_without(self):
        with mock.patch.dict(os.environ, {"SLOT": ""}): self.run_auto()
        self.yt.assert_not_called()
        self.run_auto()
        self.assertEqual(self.yt.call_count, 1); self.assertEqual(self.record()["slot"], "2026-12-28T19:30")

    def test_missing_platform_is_finished_without_a_slot(self):
        self.fb.side_effect = urllib.error.URLError("down"); self.run_auto(); self.fb.side_effect = None
        with mock.patch.dict(os.environ, {"SLOT": ""}): self.run_auto()
        self.assertEqual((self.yt.call_count, self.pub.call_count, self.fb.call_count), (1, 1, 2))

    def test_crash_on_facebook_keeps_instagram_record(self):
        self.fb.side_effect = urllib.error.URLError("down")
        self.assertIn("Not published: 001-a: facebook", self.run_auto())
        self.assertTrue(self.record()["instagram"]["ok"])
        self.fb.side_effect = None
        self.run_auto()
        self.assertEqual((self.pub.call_count, self.fb.call_count), (1, 2))

    def test_unclear_answer_is_not_retried(self):
        self.pub.side_effect = igpost.MaybePosted("timeout")
        self.run_auto(); self.run_auto()
        self.assertEqual(self.pub.call_count, 1)
        self.assertNotIn("001-a", self.run_auto(("posted",)))

    def test_posted_lists_only_confirmed(self):
        self.assertEqual(self.run_auto(("posted",)), "")
        self.run_auto()
        self.assertEqual(self.run_auto(("posted",)).split(), ["001-a"])


class InstagramAnswer(unittest.TestCase):
    def test_timeout_and_server_error_are_unclear_but_refusal_is_not(self):
        err = lambda c: urllib.error.HTTPError("u", c, "m", {}, io.BytesIO(b"{}"))
        for side, kind in ((TimeoutError(), igpost.MaybePosted), (err(500), igpost.MaybePosted), (err(400), SystemExit)):
            with mock.patch("urllib.request.urlopen", side_effect=side), self.assertRaises(SystemExit) as c:
                igpost.ig_publish("c")
            self.assertIs(type(c.exception), kind)


class English(unittest.TestCase):
    def test_spoken_numbers(self):
        for cap, want in {
            "In 1947, at Harvard": "In nineteen forty-seven, at Harvard",
            "On 3 December 1992": "On the third of December nineteen ninety-two",
            "about 15 CM across": "about fifteen centimetres across",
            "over 2,000 KM/H!": "over two thousand kilometres per hour!",
            "it cost $3,000!": "it cost three thousand dollars!",
            "NASA's rover": "NASA's rover", "about 1/12 of": "about one twelfth of", "1,507 METRES": "one thousand five hundred seven Metres",
        }.items():
            got = english.speakable(cap)
            self.assertEqual(got[1:], want[1:])

    def test_every_queued_script(self):
        import glob, re
        for f in glob.glob(os.path.join(ROOT, "video/queue*/*/script.json")):
            s = json.load(open(f, encoding="utf-8")); once = punch.punch(json.loads(json.dumps(s)))
            self.assertEqual(once, punch.punch(json.loads(json.dumps(once))), f)
            for l in once["lines"]:
                self.assertTrue(l["hi"].strip() and l["cap"], f)
                self.assertIsNone(re.search(r"\d|\b(Km|Cm|Mm|Uv|Ii)\b", english.line_en(l["cap"])), f)


if __name__ == "__main__":
    unittest.main()
