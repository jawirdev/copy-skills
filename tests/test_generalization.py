"""Synthetic media only. Verify clocks and source roles on the decoded result."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "copy-skills" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from audio import measure
from scan import scan
from external_render import command
from finish import mix
from render_audit import audit
from roughcut import frame_rate, render


def ff(*args):
    return subprocess.check_output(["ffmpeg", "-nostdin", "-n", "-v", "error",
                                    *map(str, args)], timeout=30)


class GeneralizationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_fractional_grids_and_cut(self):
        clips = [self.root / name for name in ("序 1.png", "fin.jpg")]
        for color, clip in zip(("black", "white"), clips):
            Image.new("RGB", (32, 18), color).save(clip)
        plan = self.root / "plan.json"
        plan.write_text(json.dumps({"target_ms": 2002, "events": [
            {"id": "S1", "start_ms": 0, "end_ms": 1001},
            {"id": "S2", "start_ms": 1001, "end_ms": 2002}]}), encoding="utf-8-sig")
        for n, w, h in [(24, 160, 90), (30, 96, 96), (60, 90, 160)]:
            fps = f"{n * 1000}/1001"
            with self.subTest(fps=fps):
                out = self.root / f"édit {n}.mp4"
                subprocess.run([sys.executable, str(SCRIPTS / "roughcut.py"), plan, out,
                                *clips, "--width", str(w), "--height", str(h), "--fps", fps],
                               check=True, timeout=30)
                report = audit(out, dict(fps=fps, frames=2*n, audio="absent", width=w, height=h))
                self.assertEqual(report["status"], "technical_checks_passed", report)
                raw = ff("-i", out, "-pix_fmt", "gray", "-f", "rawvideo", "-")
                centers = np.frombuffer(raw, np.uint8).reshape(-1, h, w)[:, h//2, w//2]
                self.assertEqual((centers > 128).tolist(), [False]*n + [True]*n)

    def test_consecutive_single_frame_shots(self):
        clips = [self.root / name for name in ("black.png", "white.png")]
        for color, clip in zip(("black", "white"), clips):
            Image.new("RGB", (64, 64), color).save(clip)
        times = [0, 33, 67, 100, 133, 2000]
        events = [dict(id=f"S{i}", start_ms=a, end_ms=b)
                  for i, (a, b) in enumerate(zip(times, times[1:]))]
        out = self.root / "burst.mp4"
        render(dict(events=events, target_ms=2000), (clips*3)[:5], out, 64, 64, 30)
        data = ff("-i", out, "-pix_fmt", "gray", "-f", "rawvideo", "-")
        self.assertEqual([x > 128 for x in data[::4096]], [False, True]*2 + [False]*56)

    def test_audio_only_and_unavailable_audio(self):
        track = self.root / "音 voix.wav"
        ff("-f", "lavfi", "-i", "sine=f=330:d=3:r=48000", track)
        self.assertEqual(measure(track)["audio_status"], "measured")
        with self.assertRaisesRegex(ValueError, "No moving video"):
            scan(track, self.root / "scan")
        self.assertFalse((self.root / "scan").exists())
        with self.assertRaises(FileNotFoundError):
            measure(self.root / "unavailable.wav")

    def test_visual_a_sound_b(self):
        a, b, base, out = [self.root / name for name in ("a.mkv", "b.mkv", "base.mp4", "mix.mp4")]
        for path, color, tone in [(a, "red", 440), (b, "blue", 880)]:
            ff("-f", "lavfi", "-i", f"color={color}:s=64x64:d=2:r=12",
               "-f", "lavfi", "-i", f"sine=f={tone}:d=2:r=48000",
               "-c:v", "ffv1", "-c:a", "pcm_s16le", path)
        render({"events": [{"id": "S1", "start_ms": 0, "end_ms": 2000}], "target_ms": 2000},
               [a], base, 96, 96, 24)
        self.assertEqual(measure(base)["audio_status"], "absent")
        cue = dict(id="A1", asset="track", start_ms=0, source_in_ms=0, duration_ms=2000,
                   gain_db=-3, fade_in_ms=10, fade_out_ms=10)
        result = mix(base, dict(version=1, duration_ms=2000, cues=[cue]), {"track": b}, out)
        self.assertTrue(result["decoded_video_unchanged"])
        rgb = ff("-i", out, "-pix_fmt", "rgb24", "-f", "rawvideo", "-")
        pixels = np.frombuffer(rgb, np.uint8).reshape(48, 96, 96, 3)
        self.assertTrue((pixels[..., 0] > 200).all() and (pixels[..., 2] < 30).all())
        sound = ff("-i", out, "-ac", "1", "-ar", "48000", "-f", "f32le", "-")
        samples = np.frombuffer(sound, "<f4")[24000:72000]
        self.assertEqual(np.argmax(abs(np.fft.rfft(samples))), 880)

    def test_bad_rates_and_missing_inputs(self):
        for value in (0, True, "24.5", "24/0", "-1/2", "121/1", "24/1,scale=8:8"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                frame_rate(value)
        output = self.root / "missing.mp4"
        with self.assertRaises(FileNotFoundError):
            render({"events": [{"id": "S1", "start_ms": 0, "end_ms": 2000}], "target_ms": 2000},
                   [self.root / "absent.png"], output, 96, 96, 24)
        with self.assertRaises(FileNotFoundError):
            command(self.root, dict(engine="hyperframes", width=96, height=96,
                                    fps=24, frames=48, audio="absent"), output)
        self.assertFalse(output.exists())
