"""Known trajectories and explicit omissions, without user media."""
from pathlib import Path
import sys
import unittest

SKILL=Path(__file__).resolve().parents[1]/"skills"/"copy-skills"
sys.path.insert(0,str(SKILL/"scripts"))
from motion_quality import analyze, simulate

def sample(frame,x,**kw):
    return dict(dict(frame=frame,x=x,y=.5,scale=1,rotation_deg=0),**kw)

def spec(samples,**kw):
    return dict(dict(width=1920,height=1080,fps=30,source="planned",samples=samples),**kw)

class MotionQualityTests(unittest.TestCase):
    def test_boundary_jump_and_scale(self):
        r=analyze(spec([sample(0,.4),sample(1,.41),sample(2,.65,scale=1.08,boundary=True)],
                       limits={"step_diagonal_pct":10,"scale_step_pct":5}))
        p=r["boundary_pairs"][0]
        self.assertAlmostEqual(p["dx_px"],460.8)
        self.assertAlmostEqual(p["scale_step_pct"],8)
        self.assertEqual(set(p["review_flags"]),{"step_diagonal_pct","scale_step_pct"})
        self.assertEqual(r["largest_changes"]["step_px"][0]["to"],2)

    def test_cut_and_gap_abstain(self):
        r=analyze(spec([sample(0,.1),sample(1,.9,break_before=True),sample(3,.1),sample(4,.1)]))
        self.assertEqual(r["pairs_checked"],1)
        self.assertEqual([s["reason"] for s in r["skipped"]],["intentional_break","missing_samples"])
        self.assertEqual(r["largest_changes"]["step_px"][0]["step_px"],0)
        self.assertEqual(analyze(spec([sample(0,.1),sample(2,.2)]))["status"],"insufficient_evidence")

    def test_velocity_direction_change(self):
        r=analyze(spec([sample(0,.5),sample(1,.6),sample(2,.5)]))
        self.assertAlmostEqual(r["largest_changes"]["velocity_change_px_s"][0]["velocity_change_px_s"],11520)

    def test_compare_curves_and_fps(self):
        r=simulate({"width":1920,"height":1080,"dx":.8,"dy":0,"variants":[
            {"fps":30,"duration_ms":370,"curve":"cubic_in_out"},
            {"fps":30,"duration_ms":370,"curve":"smoothstep"},
            {"fps":60,"duration_ms":370,"curve":"cubic_in_out"}]})["variants"]
        self.assertLess(r[1]["max_step_px"],r[0]["max_step_px"])
        self.assertLess(r[2]["max_step_px"],r[0]["max_step_px"])

    def test_rejects_invalid_or_nonfinite_samples(self):
        for samples in ([sample(0,.1),sample(0,.2)],
                        [sample(0,.1),sample(1,float("nan"))],
                        [sample(0,.1),sample(1,.2,scale=0)]):
            with self.assertRaises(ValueError):
                analyze(spec(samples))
