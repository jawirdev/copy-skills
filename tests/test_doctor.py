"""Tests of capability reporting; no package installation or binary execution."""
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / "skills" / "copy-skills"
sys.path.insert(0, str(SKILL / "scripts"))
from doctor import inventory


class DoctorTests(unittest.TestCase):
    def test_reports_missing_without_installing(self):
        with patch("doctor.shutil.which", return_value=None), \
                patch("doctor.importlib.util.find_spec", return_value=None), \
                patch.object(subprocess, "run") as run:
            result = inventory()
            self.assertFalse(any(result["executables_on_path"].values()))
            self.assertEqual(set(result["optional_python_modules"].values()), {"not_found"})
            self.assertIn("no installs", result["scope"])
            run.assert_not_called()

    def test_distinguishes_optional_tools(self):
        with patch("doctor.shutil.which", side_effect=lambda n: "/bin/ffmpeg" if n == "ffmpeg" else None), \
                patch("doctor.importlib.util.find_spec", side_effect=ValueError):
            result = inventory()
            self.assertTrue(result["executables_on_path"]["ffmpeg"])
            self.assertFalse(result["executables_on_path"]["ffprobe"])
            self.assertEqual(result["missing_for"]["scan"], ["ffprobe"])
            self.assertEqual(result["missing_for"]["roughcut"], [])
            self.assertIn("numpy", result["missing_for"]["layers"])
            self.assertEqual(set(result["optional_python_modules"].values()), {"unknown"})

    def test_cli_json(self):
        import json
        result = json.loads(subprocess.check_output(
            [sys.executable, str(SKILL / "scripts" / "doctor.py")], text=True))
        self.assertIn("python", result)
        self.assertIn("Local inventory only", result["scope"])
