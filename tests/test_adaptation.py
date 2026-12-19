"""Regression coverage for adaptive base timeline allocation."""
import copy
import json
from pathlib import Path
import sys
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "copy-skills"
sys.path.insert(0, str(SKILL / "scripts"))
from fit_holds import fit


class AdaptationTests(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads((SKILL / "references" / "adaptive-shots.json").read_text(encoding="utf-8"))

    def test_original_preferences(self):
        plan = fit(self.spec, 6000)
        self.assertEqual([(e["start_ms"], e["end_ms"]) for e in plan["events"]],
                         [(0, 2000), (2000, 6000)])

    def test_shorter_target_preserves_holds_and_order(self):
        before = copy.deepcopy(self.spec)
        plan = fit(self.spec, 4000)
        self.assertEqual([e["id"] for e in plan["events"]], ["S01", "S02"])
        self.assertEqual(plan["events"][0]["start_ms"], 0)
        self.assertEqual(plan["events"][0]["end_ms"], plan["events"][1]["start_ms"])
        self.assertEqual(plan["events"][-1]["end_ms"], 4000)
        for e in plan["events"]:
            self.assertGreaterEqual(e["end_ms"] - e["start_ms"], e["min_ms"])
        self.assertEqual(self.spec, before)

    def test_infeasible_holds_rejected(self):
        with self.assertRaisesRegex(ValueError, "exceed target by 1 ms"):
            fit(self.spec, 3599)

    def test_exact_minimum(self):
        self.assertEqual([e["end_ms"] for e in fit(self.spec, 3600)["events"]], [1200, 3600])

    def test_equal_weight_remainder(self):
        for s in self.spec["shots"]:
            s["preferred_ms"] = s["min_ms"]
        self.assertEqual([e["end_ms"] for e in fit(self.spec, 3601)["events"]], [1201, 3601])

    def test_bad_input_rejected(self):
        for bad in (0, True, 2.5):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                fit(self.spec, bad)
        self.spec["shots"][1]["id"] = "S01"
        with self.assertRaises(ValueError):
            fit(self.spec, 6000)

    def test_invalid_preference(self):
        self.spec["shots"][0]["preferred_ms"] = 100
        with self.assertRaises(ValueError):
            fit(self.spec, 6000)
