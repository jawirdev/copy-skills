"""Version contract and read-only update behavior."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

SKILL = Path(__file__).resolve().parents[1] / "skills" / "copy-skills"
sys.path.insert(0, str(SKILL / "scripts"))
from check_update import check, compare, decode, validate


def manifest(version):
    return {"schema": 1, "skill": "copy-skills", "version": version}


class UpdateTests(unittest.TestCase):
    def test_version_metadata_agrees(self):
        data = json.loads((SKILL / "version.json").read_text())
        front = (SKILL / "SKILL.md").read_text().split("---", 2)[1]
        self.assertEqual(yaml.safe_load(front)["metadata"]["version"], data["version"])
        validate(data)

    def test_numeric_order_and_match(self):
        for local, remote, expected in (("0.6.0", "0.10.0", "update_available"),
                                        ("0.6.0", "0.6.0", "version_match"),
                                        ("1.0.0", "0.6.0", "local_ahead")):
            self.assertEqual(compare(manifest(local), manifest(remote))["status"], expected)

    def test_invalid_manifest(self):
        for data in ({"schema": 1, "skill": "other", "version": "0.6.0"},
                     manifest("latest"), manifest("01.2.3"), manifest("0.6.0-alpha")):
            with self.subTest(data=data), self.assertRaises(ValueError):
                validate(data)
        with self.assertRaises(ValueError):
            decode(b" " * 16385)

    def test_default_never_networks(self):
        with patch("check_update.build_opener") as request:
            self.assertEqual(check()["status"], "not_checked")
            request.assert_not_called()

    def test_offline_or_invalid_remote_unknown(self):
        for error in (OSError("offline"), ValueError("invalid")):
            with patch("check_update.read_online", side_effect=error):
                self.assertEqual(check(online=True)["status"], "unknown")

    def test_local_comparison_no_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "version.json"
            original = json.dumps(manifest("99.0.0"))
            p.write_text(original)
            with patch("check_update.build_opener") as request:
                self.assertEqual(check(manifest=p)["status"], "update_available")
                request.assert_not_called()
            self.assertEqual(p.read_text(), original)

    def test_missing_local_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("check_update.build_opener") as request:
                self.assertEqual(check(Path(tmp) / "missing.json", online=True)["status"], "unknown")
                request.assert_not_called()
