"""Synthetic timeline checks. No media files or running editor are required."""

from fractions import Fraction
from pathlib import Path
import shutil
import subprocess
import unittest
import xml.etree.ElementTree as ET

from toolkit.core import Cut, Media
from toolkit.cutflow import fcpxml


SOURCE = Path('Demo & "shots" #2 – 東京.mov')


class CutFlowTests(unittest.TestCase):
    def test_fractional_rate_source_clock_and_portrait_spine(self):
        media = Media(1920, 1080, Fraction(24000, 1001), 240, timecode="01:00:00:00")
        cuts = [Cut(24, 36), Cut(96, 120)]
        root = ET.fromstring(fcpxml(SOURCE, media, cuts))
        self.assertEqual(root.get("version"), "1.13")
        asset = root.find("resources/asset")
        self.assertEqual(asset.get("start"), "18018/5s")
        self.assertEqual(asset.get("name"), SOURCE.name)
        self.assertEqual(asset.find("media-rep").get("src"), SOURCE.resolve().as_uri())
        self.assertNotIn("hasAudio", asset.attrib)
        sequence = root.find("event/project/sequence")
        self.assertEqual(sequence.get("duration"), "3003/2000s")
        target = root.find(f"resources/format[@id='{sequence.get('format')}']")
        self.assertEqual((target.get("width"), target.get("height")), ("1080", "1920"))
        self.assertEqual(target.get("frameDuration"), "1001/24000s")
        clips = sequence.findall("spine/asset-clip")
        self.assertEqual([clip.get("offset") for clip in clips], ["0s", "1001/2000s"])
        self.assertEqual([clip.get("start") for clip in clips], ["3604601/1000s", "901901/250s"])
        for clip in clips:
            self.assertEqual(clip.get("ref"), asset.get("id"))
            self.assertEqual(clip.find("adjust-conform").get("type"), "fill")

    def test_drop_frame_never_skips_media_frames(self):
        for rate, tc, origin in [
            (30000, "00:01:00;02", 1800),
            (30000, "00:10:00;00", 17982),
            (60000, "01:00:00;00", 215784),
        ]:
            with self.subTest(rate=rate, tc=tc):
                fps = Fraction(rate, 1001)
                media = Media(640, 360, fps, 100, 2, 44100, tc)
                root = ET.fromstring(fcpxml(SOURCE, media, [Cut(0, 1)]))
                asset = root.find("resources/asset")
                self.assertEqual(asset.get("start"), f"{origin / fps}s")
                self.assertEqual(asset.get("audioChannels"), "2")
                self.assertEqual(asset.get("audioRate"), "44100")
                self.assertEqual(root.find(".//sequence").get("tcFormat"), "DF")

    def test_invalid_timecode_fails_instead_of_shifting_the_edit(self):
        for tc in ("invalid", "00:01:00;01", "00:60:00:00", "00:00:00:30"):
            with self.subTest(tc=tc), self.assertRaises(ValueError):
                media = Media(640, 360, Fraction(30000, 1001), 100, timecode=tc)
                fcpxml(SOURCE, media, [Cut(1, 2)])
        with self.assertRaises(ValueError):
            fcpxml(SOURCE, Media(640, 360, Fraction(25), 100, timecode="00:00:00;01"), [Cut(1, 2)])

    def test_xml_control_characters_are_rejected(self):
        with self.assertRaises(ValueError):
            fcpxml(Path("bad\x01name.mov"), Media(640, 360, Fraction(25), 5), [Cut(0, 5)])

    def test_installed_final_cut_dtd(self):
        resources = "Contents/Frameworks/Interchange.framework/Versions/A/Resources"
        paths = [app / resources / "FCPXMLv1_13.dtd" for app in Path("/Applications").glob("Final Cut Pro*.app")]
        dtd = next((path for path in paths if path.is_file()), None)
        validator = shutil.which("xmllint")
        if not (dtd and validator):
            self.skipTest("Requires a local Final Cut Pro 1.13 DTD and xmllint")
        for channels in (0, 1, 2, 6):
            with self.subTest(channels=channels):
                media = Media(1920, 1080, Fraction(25), 150, channels)
                xml = fcpxml(SOURCE, media, [Cut(0, 25), Cut(100, 150)])
                result = subprocess.run(
                    [validator, "--nonet", "--noout", "--dtdvalid", dtd.as_uri(), "-"],
                    input=xml, capture_output=True, timeout=10,
                )
                self.assertEqual(result.returncode, 0, result.stderr.decode(errors="replace"))
