import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from toolkit.core import probe


class CommandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        cls.source = cls.root / "One shot.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                        "color=s=320x180:r=24:d=9", "-c:v", "libx264", cls.source], check=True)

    def cli(self, *args, ok=True):
        run = subprocess.run([sys.executable, "-m", "toolkit", *args], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0 if ok else 2, run.stderr)
        return run

    def test_independent_modules(self):
        for name, files in [("dashboard", ["review.html"]), ("cutflow", ["timeline.fcpxml"]),
                            ("reels", ["reel.mp4", "reel.srt"])]:
            out = self.root / name
            self.cli(name, self.source, "examples/plan.json", out)
            self.assertEqual(sorted(p.name for p in out.iterdir()), sorted(["plan.json", *files]))
        self.assertEqual(probe(self.root / "reels/reel.mp4").frames, 144)

    def test_batching_preserves_all_cues(self):
        source = self.root / "captions.srt"
        source.write_text("".join(
            f"{i+1}\n00:00:00,000 --> 00:00:01,000\nLine {i}\n\n" for i in range(33)
        ), encoding="utf-8")
        out = self.root / "batch"
        self.cli("from-srt", self.source, source, out)
        batches = [json.loads(p.read_text())["cuts"] for p in sorted(out.glob("*.json"))]
        self.assertEqual([len(batch) for batch in batches], [32, 1])
        self.assertEqual(batches[-1][0]["text"], "Line 32")

    def test_silent_video_rejected_before_transcription(self):
        out = self.root / "silent"
        result = self.cli("transcribe", self.source, out, ok=False)
        self.assertIn("audio stream", result.stderr)
        self.assertFalse(out.exists())

    def test_untrusted_inputs_do_not_create_exports(self):
        for name, payload in [("size", " " * 131073), ("nested", "[" * 3000 + "]" * 3000)]:
            plan = self.root / f"{name}.json"
            plan.write_text(payload)
            out = self.root / name
            result = self.cli("build", self.source, plan, out, ok=False)
            self.assertNotIn("Traceback", result.stderr)
            self.assertFalse(out.exists())

    def test_inspect_matches_media(self):
        result = self.cli("inspect", self.source)
        metadata = json.loads(result.stdout)
        self.assertEqual((metadata["fps"], metadata["frames"]), ("24", 216))
