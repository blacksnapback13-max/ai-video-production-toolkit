import json
import shutil
import subprocess
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from toolkit.core import Cut, Media
from toolkit.reels import render, subtitles


class SubtitleTests(unittest.TestCase):
    def test_blank_cuts_keep_time_and_fractional_rounding_does_not_drift(self):
        media = Media(320, 180, Fraction(30000, 1001), 30)
        cuts = [Cut(9, 12, "First"), Cut(2, 8), Cut(0, 21, "Étude")]
        self.assertEqual(
            subtitles(media, cuts).strip(),
            "1\n00:00:00,000 --> 00:00:00,100\nFirst\n\n"
            "2\n00:00:00,300 --> 00:00:01,001\nÉtude",
        )
        self.assertEqual(subtitles(media, [Cut(0, 30)]), "")


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class RenderTests(unittest.TestCase):
    def test_fractional_frames_reordered_with_overlap(self):
        for channels in (0, 1, 2):
            with self.subTest(channels=channels), tempfile.TemporaryDirectory() as tmp:
                source = Path(tmp) / "Editor’s cut & review.mp4"
                target = Path(tmp) / "short.mp4"
                audio = []
                if channels:
                    audio = ["-f", "lavfi", "-i", "sine=sample_rate=48000:duration=1.001",
                             "-ac", str(channels), "-c:a", "aac"]
                # A luminance ramp makes every source frame identifiable after encoding.
                subprocess.run([
                    "ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "nullsrc=s=320x180:r=30000/1001:d=1.001,geq=lum=16+6*N:cb=128:cr=128",
                    *audio, "-c:v", "libx264", "-crf", "0", "-metadata", "title=Private",
                    source,
                ], check=True)
                media = Media(320, 180, Fraction(30000, 1001), 30, channels)
                cuts = [Cut(27, 30), Cut(3, 5), Cut(4, 5)]
                render(source, media, cuts, target)
                info = json.loads(subprocess.check_output([
                    "ffprobe", "-v", "error", "-show_format", "-show_streams",
                    "-of", "json", target,
                ]))
                self.assertNotIn("title", info["format"].get("tags", {}))
                video, *sound = info["streams"]
                self.assertEqual((video["width"], video["height"]), (540, 960))
                self.assertEqual(video["codec_name"], "h264")
                self.assertEqual(Fraction(video["avg_frame_rate"]), media.fps)
                self.assertEqual(len(sound), int(bool(channels)))
                if channels:
                    self.assertEqual(sound[0]["codec_name"], "aac")
                    self.assertEqual(sound[0]["channels"], channels)
                    self.assertAlmostEqual(float(sound[0]["duration"]), 0.2002, delta=0.002)

                pixels = subprocess.check_output([
                    "ffmpeg", "-v", "error", "-i", target, "-vf", "scale=2:2",
                    "-f", "rawvideo", "-pix_fmt", "yuv420p", "-",
                ])
                # Each 2x2 frame contains four luma bytes and two chroma bytes.
                self.assertEqual(len(pixels), 6 * 6)
                for value, frame in zip(pixels[::6], [27, 28, 29, 3, 4, 4]):
                    self.assertAlmostEqual(value, 16 + 6 * frame, delta=3)

                before = target.read_bytes()
                self.assertLess(before.index(b"moov"), before.index(b"mdat"))
                with self.assertRaises(FileExistsError):
                    render(source, media, cuts, target)
                self.assertEqual(target.read_bytes(), before)
