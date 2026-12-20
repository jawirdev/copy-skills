"""Isolated package smoke tests, including Windows and macOS without site packages."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class PortableTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        src = Path(__file__).resolve().parents[1] / "skills" / "copy-skills"
        self.pkg = shutil.copytree(src, self.work / "Édit 東京" / src.name,
                                   ignore=shutil.ignore_patterns("__pycache__"))
        self.env = {k: os.environ[k] for k in ("SystemRoot", "WINDIR", "TMP", "TEMP", "TMPDIR")
                    if k in os.environ}
        self.env.update(PATH=str(self.work), HOME=str(self.work), USERPROFILE=str(self.work))

    def cli(self, script, *args):
        return subprocess.check_output(
            [sys.executable, "-B", "-S", str(self.pkg / "scripts" / script), *args],
            cwd=self.work, env=self.env, timeout=15)

    def test_no_media_stack(self):
        info = json.loads(self.cli("doctor.py"))
        self.assertFalse(any(info["executables_on_path"].values()))
        self.assertEqual(set(info["optional_python_modules"].values()), {"not_found"})
        self.assertEqual(info["missing_for"]["roughcut"], ["ffmpeg"])
        self.assertIn("PIL", info["missing_for"]["layers"])
        self.assertEqual(json.loads(self.cli("check_update.py"))["status"], "not_checked")
        report = json.loads(self.cli("check_update.py", "--manifest", str(self.pkg / "version.json")))
        self.assertEqual(report["status"], "version_match")

    def test_profile_round_trip(self):
        data = {"duration_ms": 1000, "version": 1, "rules": {"title": "مرحبا 世界"},
                "events": [{"id": "S01", "start_ms": 0, "end_ms": 1000, "timing": "scale"}]}
        source = self.work / "café 日本.json"
        source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8-sig")
        self.cli("retime.py", source.name, "2400", "plan.json")
        plan = json.loads((self.work / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["rules"], data["rules"])
        self.assertEqual(plan["events"][0]["end_ms"], 2400)

    def test_brief_only_shot_timing(self):
        shots = [{"id": "S1", "role": "Pembuka", "min_ms": 900, "preferred_ms": 1200},
                 {"id": "S2", "role": "結論", "min_ms": 800, "preferred_ms": 1100}]
        (self.work / "brief.json").write_text(json.dumps({"shots": shots}), encoding="utf-8")
        self.cli("fit_holds.py", "brief.json", "2000", "shots.json")
        a, b = json.loads((self.work / "shots.json").read_bytes())["events"]
        self.assertEqual((a["end_ms"], b["start_ms"], b["end_ms"], b["role"]),
                         (1050, 1050, 2000, "結論"))

    def test_cue_report_without_renderer_or_site_packages(self):
        cues = self.pkg / "references" / "cues-example.json"
        self.cli("audio.py", "cues", str(cues), "report.json")
        self.assertEqual(json.loads((self.work / "report.json").read_bytes())["status"],
                         "review_required")

    def test_candidate_manifest_offline(self):
        data = json.loads((self.pkg / "version.json").read_bytes())
        local = self.pkg / "version.json"
        remote = self.work / "next.json"
        for a, b, expected in (("0.16.0", "1.0.0-rc.1", "update_available"),
                               ("1.0.0-rc.2", "1.0.0-rc.10", "update_available"),
                               ("1.0.0-rc.1", "1.0.0", "update_available"),
                               ("1.0.0", "1.0.0-rc.1", "local_ahead"),
                               ("1.0.0-rc.1", "1.0.0-rc.1", "version_match"),
                               ("1.0.0", "1.0.0-rc.01", "unknown")):
            local.write_text(json.dumps(dict(data, version=a)), encoding="utf-8")
            remote.write_text(json.dumps(dict(data, version=b)), encoding="utf-8")
            result = json.loads(self.cli("check_update.py", "--manifest", str(remote)))
            self.assertEqual(result["status"], expected)
            self.assertEqual(json.loads(local.read_bytes())["version"], a)
