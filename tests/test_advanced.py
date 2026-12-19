"""Ground-truth synthetic checks for optional advanced tools (required in CI)."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import cv2
import numpy as np
from PIL import Image

SKILL = Path(__file__).resolve().parents[1] / "skills" / "copy-skills"
sys.path.insert(0, str(SKILL / "scripts"))
from beats import analyze, analyze_file, SR
from motion import estimate, sequence


class BeatTests(unittest.TestCase):
    def test_silence_abstains(self):
        result = analyze(np.zeros(SR*3, dtype=np.float32))
        self.assertEqual(result["status"], "insufficient_evidence")
        self.assertIsNone(result["tempo_bpm_estimate"])

    def test_periodic_clicks(self):
        # Original synthetic impulse-like bursts at known 500 ms intervals.
        rng = np.random.default_rng(7)
        y = np.zeros(SR*12, dtype=np.float32)
        for t in np.arange(.5, 11.6, .5):
            i = round(t*SR)
            y[i:i+220] = rng.normal(0, .25, 220) * np.hanning(220)
        result = analyze(y)
        self.assertEqual(result["status"], "estimated_review_required")
        self.assertAlmostEqual(result["tempo_bpm_estimate"], 120, delta=5)
        b = result["beat_candidates_ms"]
        self.assertGreaterEqual(len(b), 12)
        self.assertGreaterEqual(sum(abs(t-round(t/500)*500) <= 80 for t in b)/len(b), .8)

    def test_invalid_samples(self):
        with self.assertRaises(ValueError):
            analyze(np.array([float("nan")], dtype=np.float32))

    def test_absent_audio_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"silent.mp4"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-f","lavfi","-i",
                            "color=black:s=160x90:r=10:d=0.3","-c:v","libx264",str(path)], check=True)
            self.assertEqual(analyze_file(path)["status"], "audio_absent")


def texture():
    rng = np.random.default_rng(12)
    a = np.zeros((240, 320), dtype=np.uint8)
    for _ in range(240):
        x, y = rng.integers(20, 300), rng.integers(20, 220)
        cv2.circle(a, (int(x), int(y)), 3, int(rng.integers(70, 255)), -1)
    return a


class MotionTests(unittest.TestCase):
    def test_translation(self):
        a = texture()
        b = cv2.warpAffine(a, np.float32([[1,0,7],[0,1,-4]]), (320,240))
        t = estimate(a,b,40,[20,20,280,200])["transform"]
        self.assertIsNotNone(t)
        self.assertAlmostEqual(t["center_dx_px"],7,delta=.5)
        self.assertAlmostEqual(t["center_dy_px"],-4,delta=.5)
        self.assertAlmostEqual(t["apparent_speed_px_per_s"],201.56,delta=15)

    def test_scale_rotation(self):
        a = texture()
        m = cv2.getRotationMatrix2D((160,120),-4,1.04)
        b = cv2.warpAffine(a,m,(320,240))
        t = estimate(a,b,40,[20,20,280,200])["transform"]
        self.assertIsNotNone(t)
        self.assertAlmostEqual(t["rotation_clockwise_deg"],4,delta=1)
        self.assertAlmostEqual(t["scale_ratio"],1.04,delta=.025)

    def test_blank_and_invalid(self):
        a = np.zeros((90,160),np.uint8)
        self.assertIsNone(estimate(a,a,40)["transform"])
        for box in ([0,0,200,90],[0,0,True,20]):
            with self.assertRaises(ValueError):
                estimate(a,a,40,box)
        with self.assertRaises(ValueError):
            estimate(a,a,0)

    def test_sequence_respects_cut(self):
        a = texture()
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            Image.fromarray(a).save(d/"a.png")
            Image.fromarray(a).save(d/"b.png")
            spec = {"frames":[{"path":"a.png","time_ms":0},
                              {"path":"b.png","time_ms":40,"break_before":True}]}
            self.assertEqual(sequence(spec,d)["pairs"][0]["status"],"skipped_boundary")
            spec["frames"][1]["time_ms"]=0
            with self.assertRaises(ValueError):
                sequence(spec,d)
