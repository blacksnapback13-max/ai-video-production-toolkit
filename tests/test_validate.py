import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class ValidateTests(unittest.TestCase):
    def check_plan(self, path="examples/plan.json", fps="24", frames="216", *, valid=True):
        run = subprocess.run(
            [sys.executable, "-B", "-m", "toolkit", "validate", path, "--fps", fps, "--frames", frames],
            env={**os.environ, "PATH": ""}, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(run.returncode, 0 if valid else 2, run.stderr)
        self.assertEqual(run.stderr if valid else run.stdout, "")
        result = json.loads(run.stdout if valid else run.stderr)
        self.assertIs(result["valid"], valid)
        return result

    def test_demo_without_media_tools(self):
        self.assertEqual(self.check_plan(), {
            "valid": True, "fps": "24", "cuts": 3, "total_frames": 144, "duration": "6",
        })

    def test_fractional_rate_repeated_cuts_and_no_writes(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "synthetic.json"
            data = b'{"version":1,"fps":"30000/1001","cuts":[{"start":30,"end":60},{"start":30,"end":60}]}'
            path.write_bytes(data)
            result = self.check_plan(path, fps="30000/1001", frames="60")
            self.assertEqual((result["total_frames"], result["duration"]), (60, "1001/500"))
            self.assertEqual(list(Path(folder).iterdir()), [path])
            self.assertEqual(path.read_bytes(), data)

    def test_invalid_plans_have_actionable_diagnostics(self):
        errors = {
            "beyond-source": "216",
            "boolean-start": "integer",
            "duplicate-key": "Duplicate",
            "extra-field": "optional text",
            "multiline": "single caption",
            "wrong-rate": "24",
        }
        for name, hint in errors.items():
            with self.subTest(name=name):
                path = Path("tests/fixtures/validate") / f"{name}.json"
                result = self.check_plan(path, valid=False)
                self.assertIn(hint, result["error"])
                self.assertNotIn("hidden", result["error"])

    def test_invalid_metadata(self):
        for fps, frames in [("0", "1"), ("24/0", "1"), ("121", "1"), ("24", "0"),
                            ("24", "1.5"), ("24", "-2"), ("1e10000000", "216")]:
            with self.subTest(fps=fps, frames=frames):
                result = self.check_plan(fps=fps, frames=frames, valid=False)
                self.assertIn("--", result["error"])

    def test_unreadable_and_malformed_inputs_do_not_expose_content(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "hidden-name.json"
            for data in (None, b"hidden", b"hidden\xff", b" " * 131073):
                if data is not None:
                    path.write_bytes(data)
                result = self.check_plan(path, valid=False)
                self.assertTrue(result["error"])
                self.assertNotIn("hidden", result["error"])
