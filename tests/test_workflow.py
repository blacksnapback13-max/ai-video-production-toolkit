import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from toolkit.core import probe


class WorkflowTests(unittest.TestCase):
    def test_from_blank_folder_to_reedit(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "First pass"
            cli = [sys.executable, "-m", "toolkit"]
            subprocess.run([*cli, "demo", out], check=True)
            self.assertEqual(probe(out / "reel.mp4").frames, 144)
            self.assertEqual(probe(out / "source.mp4").frames, 216)
            xml = ET.parse(out / "timeline.fcpxml")
            self.assertEqual(xml.find(".//sequence").get("duration"), "6s")
            self.assertEqual(len(xml.findall(".//asset-clip")), 3)
            self.assertIn("00:00:06,000", (out / "reel.srt").read_text())
            self.assertIn("reel.mp4", (out / "review.html").read_text())
            failure = subprocess.run([*cli, "demo", out], capture_output=True)
            self.assertNotEqual(failure.returncode, 0)
            self.assertIn(b"exists", failure.stderr.lower())
            plan = json.loads((out / "plan.json").read_text())
            plan["cuts"] = [plan["cuts"][1]]
            plan["cuts"][0]["text"] = "</script><script>alert(1)</script>"
            custom = Path(tmp) / "recut.json"
            custom.write_text(json.dumps(plan))
            second = Path(tmp) / "Second"
            subprocess.run([*cli, "build", out / "source.mp4", custom, second], check=True)
            self.assertNotIn("<script>alert(1)", (second / "review.html").read_text())
            self.assertEqual(probe(second / "reel.mp4").frames, 36)
            self.assertEqual(ET.parse(second / "timeline.fcpxml").find(".//sequence").get("duration"), "3/2s")
