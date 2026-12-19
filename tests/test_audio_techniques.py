"""Synthetic audio checks and bundled card validation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image
SKILL = Path(__file__).resolve().parents[1] / "skills" / "copy-skills"
sys.path.insert(0, str(SKILL / "scripts"))
from audio import measure, onsets, parse_levels, parse_silences, sync
from layers import prepare, paint


class AudioTests(unittest.TestCase):
    def test_final_loudness_summary(self):
        log = " I: -90 LUFS\nSummary:\n I: -23.0 LUFS\n LRA: 2.1 LU\n Peak: -1.2 dBFS"
        self.assertEqual(parse_levels(log), {"integrated_lufs": -23.0,
                         "loudness_range_lu": 2.1, "true_peak_dbfs": -1.2})

    def test_silence_intervals(self):
        log = "[silencedetect @ a] silence_start: 0.2\n[silencedetect @ a] silence_end: 0.7 | silence_duration: 0.5"
        intervals, pending = parse_silences(log)
        self.assertEqual(intervals[0]["duration_s"], 0.5)
        self.assertIsNone(pending)

    def test_real_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.wav"
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi",
                            "-i", "sine=frequency=440:duration=1",
                            "-af", "adelay=500,apad=pad_dur=0.5", str(path)], check=True)
            report = measure(path)
            self.assertEqual(report["audio_status"], "measured")
            self.assertIsNotNone(report["measurements"]["integrated_lufs"])
            self.assertIsNotNone(report["measurements"]["true_peak_dbfs"])
            self.assertTrue(any(s["duration_s"] >= .45 for s in report["silences"]))

    def test_no_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "silent.mkv"
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi",
                            "-i", "color=black:s=160x90:d=0.4", "-c:v", "ffv1", str(path)], check=True)
            self.assertEqual(measure(path)["audio_status"], "absent")

    def test_onsets_and_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "scan.json").write_text('{"audio_index":1,"origin_us":0}')
            (p / "audio.csv").write_text("time_ms,rms_dbfs\n0,-inf\n10,-20\n20,-55\n30,-20\n100,-55\n110,-20\n")
            self.assertEqual([r["time_ms"] for r in onsets(p)["candidates"]], [10, 110])

    def test_sync_offsets(self):
        rows = sync([400, 900, 1400], [420, 880, 1420])["anchor_pairs"]
        self.assertEqual([r["audio_minus_visual_ms"] for r in rows], [-20, 20, -20])
        with self.assertRaises(ValueError):
            sync([2, 1], [0])


class TechniqueTests(unittest.TestCase):
    def test_card_poses_and_contract(self):
        cards = json.loads((SKILL / "references" / "technique-cards.json").read_text())["cards"]
        self.assertEqual(len(cards), len({c["id"] for c in cards}))
        with tempfile.TemporaryDirectory() as tmp:
            photo = Path(tmp) / "photo.png"
            Image.new("RGB", (80, 60), "#ee5555").save(photo)
            font = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
            self.assertTrue(font.is_file(), "CI requires fonts-dejavu-core")
            for card in cards:
                with self.subTest(card=card["id"]):
                    self.assertTrue(card["purpose"] and card["avoid"])
                    layer = card["layer"]
                    prepared = prepare(layer, {"photo": photo, "title": font})
                    for ms in (0, layer["end_ms"] // 2, layer["end_ms"] - 1):
                        canvas = Image.new("RGBA", (160, 90), "#202020")
                        paint(canvas, layer, prepared, ms)
                    self.assertNotEqual(canvas.getbbox(), None)
                    self.assertNotEqual(canvas.tobytes(), Image.new("RGBA", (160, 90), "#202020").tobytes())
