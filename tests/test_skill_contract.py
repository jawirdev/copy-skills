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
        files = {p.relative_to(SKILL).as_posix() for p in SKILL.rglob("*") if p.is_file()}
        for doc in SKILL.rglob("*.md"):
            text = doc.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if link.startswith(("https://", "#")):
                    continue
                with self.subTest(doc=doc.name, link=link):
                    path = (doc.parent / link.split("#")[0]).resolve()
                    self.assertIn(path.relative_to(SKILL).as_posix(), files)
            for script in re.findall(r"(?<!/)scripts/[a-z_]+\.py", text):
                self.assertIn(script, files)

    def test_guides_and_examples_are_reachable(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        guides = list((SKILL / "references").glob("*.md"))
        linked = set(re.findall(r"\]\((references/[^)]+)\)", entry))
        for guide in guides:
            self.assertIn(guide.relative_to(SKILL).as_posix(), linked)
            text = guide.read_text(encoding="utf-8")
            linked.update("references/" + path for path in re.findall(r"\]\(([^/()]+\.json)\)", text))
        for example in (SKILL / "references").glob("*.json"):
            self.assertIn(example.relative_to(SKILL).as_posix(), linked)

    def test_agent_prompt(self):
        config = yaml.safe_load((SKILL / "agents/openai.yaml").read_text(encoding="utf-8"))
        self.assertIn("$" + SKILL.name, config["interface"]["default_prompt"])

    def test_bundled_license_and_json(self):
        self.assertEqual((ROOT / "LICENSE").read_bytes(), (SKILL / "LICENSE").read_bytes())
        for path in (SKILL / "references").glob("*.json"):
            with self.subTest(path=path.name):
                json.loads(path.read_text(encoding="utf-8"))
