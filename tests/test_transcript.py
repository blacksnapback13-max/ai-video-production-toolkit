from fractions import Fraction
import unittest

from toolkit.core import Media, Cut
from toolkit.transcript import from_srt


class TranscriptTests(unittest.TestCase):
    media = Media(640, 360, Fraction(24000, 1001), 96)

    def test_multiline_non_english(self):
        data = "\ufeff1\r\n00:00:00,200 --> 00:00:01,002\r\nUna\r\ntoma.\r\n\r\n"
        self.assertEqual(from_srt(data, self.media), [Cut(5, 24, "Una toma.")])

    def test_consecutive_cues_use_same_boundary(self):
        data = ("1\n00:00:00,000 --> 00:00:01,080\nOpen\n\n"
                "2\n00:00:01,080 --> 00:00:04,004\nClose")
        a, b = from_srt(data, self.media)
        self.assertEqual(a.end, b.start)
        self.assertEqual(b.end, self.media.frames)

    def test_broken_cues_are_not_silently_dropped(self):
        for data in ["", "1\ninvalid\nWords", "1\n00:00:04,500 --> 00:00:08,000\nToo late",
                     "2\n00:00:02,500 --> 00:00:02,000\nBackwards"]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                from_srt(data, self.media)
