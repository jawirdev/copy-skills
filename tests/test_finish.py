"""Synthetic end-to-end media finishing tests."""
import array
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image
SKILL = Path(__file__).resolve().parents[1] / "skills" / "copy-skills"
sys.path.insert(0, str(SKILL / "scripts"))
from finish import bind, mix, validate, verify
from roughcut import render as roughcut
from layers import render as layer_render


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", *map(str, args)], check=True)


def plan():
    return {"version": 1, "duration_ms": 1000, "cues": [
        {"id": "A01", "asset": "tone", "start_ms": 400, "source_in_ms": 0,
         "duration_ms": 200, "gain_db": -6, "fade_in_ms": 10, "fade_out_ms": 10}]}


class FinishTests(unittest.TestCase):
    def test_plan_rejects_bad_cues(self):
        for fields in ({"start_ms": -1}, {"duration_ms": 601}, {"gain_db": float("nan")},
                       {"fade_in_ms": 201}, {"start_ms": True}, {"filter": "bad"}):
            p = plan()
            p["cues"][0].update(fields)
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                validate(p)

    def test_unique_bindings(self):
        with self.assertRaises(ValueError):
            bind(["a=x", "a=y"])

    def test_full_pipeline_and_audio_timing(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            photo, base, overlay, tone, output = [p / name for name in
                ("photo.png", "base.mp4", "overlay.mp4", "tone.wav", "final.mp4")]
            Image.new("RGB", (80, 60), "#c04030").save(photo)
            roughcut({"target_ms": 1000, "events": [{"id": "S01", "start_ms": 0, "end_ms": 1000}]},
                     [photo], base, 160, 90, 20)
            layer = {"id": "M01", "asset": "photo", "start_ms": 0, "end_ms": 1000,
                     "keys": [{"ms": 0, "height": .2}, {"ms": 400, "height": .5}]}
            layer_render(base, [layer], {"photo": photo}, overlay)
            ff("-f", "lavfi", "-i", "sine=frequency=880:duration=0.3", tone)
            report = mix(overlay, plan(), {"tone": tone}, output)
            self.assertTrue(report["decoded_video_unchanged"])
            self.assertEqual(verify(output, 1000, "present", 160, 90)["status"], "technical_checks_passed")
            data = subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-i", str(output),
                "-map", "0:a:0", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"])
            samples = array.array("f")
            samples.frombytes(data)
            def rms(a, b):
                values = samples[a*48:b*48]
                return math.sqrt(sum(x*x for x in values)/len(values))
            self.assertLess(rms(100, 350), .002)
            self.assertGreater(rms(430, 570), .01)
            self.assertLess(rms(650, 900), .002)
            with self.assertRaises(FileExistsError):
                mix(overlay, plan(), {"tone": tone}, output)

    def test_short_source_and_existing_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            base, tone, output = p/"base.mp4", p/"short.wav", p/"out.mp4"
            ff("-f", "lavfi", "-i", "color=black:s=160x90:r=20:d=1",
               "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
               "-c:v", "libx264", "-c:a", "aac", base)
            ff("-f", "lavfi", "-i", "sine=frequency=440:duration=0.05", tone)
            with self.assertRaisesRegex(ValueError, "explicit replacement"):
                mix(base, plan(), {"tone": tone}, output)
            spec = plan()
            spec["replace_base_audio"] = True
            with self.assertRaisesRegex(ValueError, "exceeds decoded source"):
                mix(base, spec, {"tone": tone}, output)
            self.assertFalse(output.exists())

    def test_verify_declared_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"silent.mp4"
            ff("-f", "lavfi", "-i", "color=black:s=160x90:r=20:d=1", "-c:v", "libx264", path)
            result = verify(path, 2000, "present", 320, 180)
            self.assertEqual(result["status"], "fail")
            self.assertEqual(len(result["issues"]), 3)
