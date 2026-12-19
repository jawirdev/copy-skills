"""Check the portable skill package and documented reference paths."""
import json
from pathlib import Path
import re
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "copy-skills"


class SkillContractTests(unittest.TestCase):
    def test_frontmatter(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        frontmatter, body = text[4:].split("\n---\n", 1)
        data = yaml.safe_load(frontmatter)
        self.assertEqual(data["name"], SKILL.name)
        self.assertRegex(data["name"], r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        self.assertLessEqual(len(data["name"]), 64)
        self.assertIsInstance(data["description"], str)
        self.assertTrue(1 <= len(data["description"]) <= 1024)
        self.assertEqual(data["license"], "MIT")
        self.assertTrue(1 <= len(data["compatibility"]) <= 500)
        self.assertTrue(all(isinstance(v, str) for v in data["metadata"].values()))
        self.assertLessEqual(len(text.splitlines()), 500)
        self.assertTrue(body.strip())

    def test_local_links_and_scripts(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\(([^)]+)\)", text)
        scripts = re.findall(r"scripts/[a-z_]+\.py", text)
        for target in set(links + scripts):
            with self.subTest(target=target):
                self.assertTrue((SKILL / target).is_file())
                self.assertTrue((SKILL / target).resolve().is_relative_to(SKILL))

    def test_bundled_license_and_json(self):
        self.assertEqual((ROOT / "LICENSE").read_bytes(), (SKILL / "LICENSE").read_bytes())
        for path in (SKILL / "references").glob("*.json"):
            with self.subTest(path=path.name):
                json.loads(path.read_text(encoding="utf-8"))
