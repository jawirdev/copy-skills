"""Regression checks for upstream-adapted pacing tools."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "copy-skills"
sys.path.insert(0, str(SKILL / "scripts"))
from pacing import compare, detect_cuts, profile


class PacingTests(unittest.TestCase):
    def test_reviewed_stats(self):
        p = profile(6000, [1.2, 4.0])
        self.assertEqual(p["metrics"]["shots"], 3)
        self.assertEqual(p["metrics"]["cuts_per_min"], 20)
        self.assertEqual(p["metrics"]["shot_len_median"], 2)
        self.assertEqual(sum(p["cuts_by_normalized_tenth"]), 2)

    def test_short_shots_not_discarded(self):
        p = profile(1000, [0.02, 0.04])
        self.assertEqual(p["metrics"]["shots"], 3)

    def test_no_cuts(self):
        self.assertEqual(profile(1000, [])["metrics"]["shots"], 1)

    def test_bad_cuts(self):
        for cuts in ([0], [1], [0.5, 0.5], [0.8, 0.2], [True], [float("nan")]):
            with self.subTest(cuts=cuts), self.assertRaises(ValueError):
                profile(1000, cuts)

    def test_compare_recomputes_metrics(self):
        a, b = profile(6000, [1.2, 4.0]), profile(12000, [2.4, 8.0])
        a["metrics"]["cuts_per_min"] = 999
        row = next(r for r in compare(a, b)["metrics"] if r["metric"] == "cuts_per_min")
        self.assertEqual(row["delta"], -10)
        self.assertEqual(compare(a, b)["reference_bins"], compare(a, b)["target_bins"])

    def test_reject_mixed_basis_and_threshold(self):
        a = profile(1000, [], "scene_candidates", 0.3)
        for b in (profile(1000, []), profile(1000, [], "scene_candidates", 0.2)):
            with self.assertRaises(ValueError):
                compare(a, b)

    def test_actual_scene_candidate(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cut.mkv"
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi",
                            "-i", "color=black:s=160x90:r=10:d=1",
                            "-f", "lavfi", "-i", "color=white:s=160x90:r=10:d=1",
                            "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0",
                            "-c:v", "ffv1", str(path)], check=True)
            cuts = detect_cuts(path, 0.3)
            self.assertEqual(len(cuts), 1)
            self.assertAlmostEqual(cuts[0], 1.0, places=2)
