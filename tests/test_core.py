from fractions import Fraction
import unittest

from toolkit.core import Cut, Media, parse_plan, validate, parse_probe


class PlanTests(unittest.TestCase):
    media = Media(1280, 720, Fraction(25), 250)

    def test_reorder_repeat_and_unicode(self):
        value = '{"version":1,"fps":"25","cuts":[{"start":10,"end":12,"text":"Hola 🎬"},{"start":3,"end":12}]}'
        self.assertEqual(parse_plan(value, self.media), [Cut(10, 12, "Hola 🎬"), Cut(3, 12)])

    def test_ambiguous_plans_are_rejected(self):
        for data in ('[]', '{}', 'null', '{"version":true,"fps":"25","cuts":[]}',
                     '{"version":1,"fps":"24","cuts":[{"start":1,"end":2}]}',
                     '{"version":1,"fps":"25","cuts":[{"start":1,"end":2,"extra":5}]}',
                     '{"version":1,"fps":"25","cuts":[{"start":1,"start":2,"end":4}]}'):
            with self.subTest(data=data), self.assertRaises(ValueError):
                parse_plan(data, self.media)

    def test_invalid_ranges_and_captions(self):
        for cuts in ([], [Cut(0, 1)] * 33, [Cut(0, 0)], [Cut(-1, 2)], [Cut(True, 2)],
                     [Cut(2.0, 5)], [Cut(0, 251)], [Cut(0, 1, "a\n\nb")], [Cut(0, 2, "\0")]):
            with self.subTest(cuts=cuts), self.assertRaises(ValueError):
                validate(cuts, self.media)

    def test_probe_metadata(self):
        video = dict(codec_type="video", width=3840, height=2160, nb_frames="300",
                     avg_frame_rate="30000/1001", r_frame_rate="30000/1001")
        streams = [video, dict(codec_type="data", tags={"timecode": "01:00:00;00"})]
        self.assertEqual(parse_probe({"streams": streams}), Media(
            3840, 2160, Fraction(30000, 1001), 300, timecode="01:00:00;00"))
        for changes in (dict(avg_frame_rate="25/1"), dict(nb_frames="N/A"),
                        dict(side_data_list=[dict(rotation=90)]), dict(start_time="1.0")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                parse_probe({"streams": [dict(video, **changes)]})
