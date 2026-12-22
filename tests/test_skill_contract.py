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

    def test_optional_visual_companions_contract(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        guide = (SKILL / "references/visual-companions.md").read_text(encoding="utf-8")
        manifest = json.loads((SKILL / "version.json").read_text(encoding="utf-8"))
        data = yaml.safe_load(entry[4:].split("\n---\n", 1)[0])
        self.assertEqual(data["metadata"]["version"], manifest["version"])
        self.assertIn("references/visual-companions.md", entry)
        links = re.findall(r"\]\((https://github\.com/[^)]+)\)", guide)
        self.assertEqual(len(links), 6)
        for link in links:
            self.assertRegex(link, r"/blob/[0-9a-f]{40}/")
        self.assertIn("not a closed taxonomy", guide)
        self.assertIn("No companion is required", guide)
        self.assertIn("do not activate hooks", guide)
        self.assertIn("No automatic paid CLI/API fallback", guide)
        self.assertIn("mark quality unverified", guide)

    def test_font_discovery_routing_and_boundaries(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        guide = (SKILL / "references/font-discovery.md").read_text(encoding="utf-8")
        typography = (SKILL / "references/typography-review.md").read_text(encoding="utf-8")
        self.assertIn("references/font-discovery.md", entry)
        self.assertIn("font-discovery.md", typography)
        self.assertIn("Search outside this list", guide)
        self.assertIn("explicit authorization for that transfer", guide)
        self.assertIn("not a cap on discovery", guide)
        self.assertIn("instead of silently substituting", guide)
