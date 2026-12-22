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

    def test_review_tasks_report_actual_missing_prerequisites(self):
        # A host with neither FFmpeg nor third-party Python modules must
        # not confuse a still-only or reviewed-evidence task with decoding.
        with patch("doctor.shutil.which", return_value=None), \
                patch("doctor.importlib.util.find_spec", return_value=None):
            missing = inventory()["missing_for"]
        expected = {
            "measure": ["ffmpeg", "PIL"],
            "match_font": ["ffmpeg", "PIL", "numpy"],
            "font_review_stills": ["PIL", "numpy"],
            "font_review_video": ["ffmpeg", "PIL", "numpy"],
            "pacing_video": ["ffmpeg"], "pacing_reviewed": [],
            "audio_measure": ["ffmpeg", "ffprobe"],
            "audio_onsets": [], "audio_sync": [], "audio_cues": [],
            "retime": [], "fit_holds": [], "motion_quality": [],
        }
        for task, dependencies in expected.items():
            with self.subTest(task=task):
                self.assertEqual(missing[task], dependencies)

    def test_still_review_does_not_require_video_tools(self):
        with patch("doctor.shutil.which", return_value=None), \
                patch("doctor.importlib.util.find_spec",
                      side_effect=lambda n: object() if n in ("PIL", "numpy") else None):
            missing = inventory()["missing_for"]
        self.assertEqual(missing["font_review_stills"], [])
        self.assertEqual(missing["font_review_video"], ["ffmpeg"])
        self.assertEqual(missing["match_font"], ["ffmpeg"])
        self.assertEqual(missing["audio_measure"], ["ffmpeg", "ffprobe"])

    def test_cli_json(self):
        import json
        result = json.loads(subprocess.check_output(
            [sys.executable, str(SKILL / "scripts" / "doctor.py")], text=True))
        self.assertIn("python", result)
        self.assertIn("Local inventory only", result["scope"])
