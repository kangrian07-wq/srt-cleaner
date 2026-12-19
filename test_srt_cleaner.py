import unittest
from srt_cleaner import parse_srt, clean, render_srt, fmt_ts

MESSY = """3
00:00:04,000 --> 00:00:06,500
Second line

1
00:00:01,000 --> 00:00:04,500
First line

2
00:00:03,000 --> 00:00:03,500

"""

class TestSrtCleaner(unittest.TestCase):
    def test_sorts_drops_empty_and_fixes_overlap(self):
        cues = clean(parse_srt(MESSY))
        self.assertEqual([c.text for c in cues], ["First line", "Second line"])
        self.assertLessEqual(cues[0].end, cues[1].start)
    def test_renumbers_from_one(self):
        out = render_srt(clean(parse_srt(MESSY)))
        self.assertTrue(out.startswith("1\n00:00:01,000"))
        self.assertIn("\n2\n00:00:04,000", out)
    def test_shift_and_clamp_at_zero(self):
        cues = clean(parse_srt(MESSY), shift_ms=-2000)
        self.assertEqual(cues[0].start, 0)
        self.assertEqual(fmt_ts(3661500), "01:01:01,500")
    def test_min_gap(self):
        cues = clean(parse_srt(MESSY), min_gap_ms=200)
        self.assertLessEqual(cues[0].end, cues[1].start - 200)

if __name__ == "__main__":
    unittest.main()
