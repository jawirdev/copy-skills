"""Run with python3 -m unittest discover -s tests -v."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "copy-skills"
sys.path.insert(0, str(SKILL / "scripts"))
from retime import project
from scan import scan
from roughcut import render


def read_rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class ScanTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.source = self.base / "video.mkv"
        self.out = self.base / "analysis"

    def make(self, video, *options):
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi",
                        "-i", video, *options, "-c:v", "ffv1", str(self.source)],
                       check=True)

    def test_flash_and_delayed_audio_stream(self):
        self.make("color=white:s=160x90:d=2:r=25,"
                  "drawbox=color=black:t=fill:enable='eq(n,5)+gte(n,25)'",
                  "-itsoffset", "0.96", "-f", "lavfi", "-i",
                  "sine=f=500:d=0.16:r=48000", "-c:a", "pcm_s16le")
        self.assertEqual(scan(self.source, self.out), {"frames": 50, "audio_windows": 16})
        frames = read_rows(self.out / "frames.csv")
        changes = [int(r["frame"]) for r in frames if float(r["y_diff"]) > 100]
        self.assertEqual(changes, [5, 6, 25])
        onset = float(read_rows(self.out / "audio.csv")[0]["time_ms"])
        self.assertEqual(onset - float(frames[25]["time_ms"]), -40)

    def test_stills_and_short_clip_fill_12_seconds(self):
        self.make("color=white:s=160x90:d=0.4:r=25")
        still = self.base / "black.ppm"
        still.write_bytes(b"P6\n160 90\n255\n" + bytes(160 * 90 * 3))
        profile = json.loads((SKILL / "references/example.json").read_text(encoding="utf-8"))
        plan = project(profile, 12000)
        preview = self.base / "preview.mp4"
        render(plan, [still, self.source, still], preview, 160, 90, 25)
        counts = scan(preview, self.out)
        self.assertEqual(counts, {"frames": 300, "audio_windows": 0})
        frames = read_rows(self.out / "frames.csv")
        self.assertEqual([int(r["frame"]) for r in frames if float(r["y_diff"]) > 100],
                         [60, 200])

    def test_variable_timestamps_without_audio(self):
        self.make("color=black:s=160x90:d=1:r=10", "-vf",
                  "select='eq(n,0)+eq(n,1)+eq(n,4)+eq(n,9)'", "-fps_mode", "vfr")
        scan(self.source, self.out)
        frames = read_rows(self.out / "frames.csv")
        self.assertEqual([float(r["time_ms"]) for r in frames], [0, 100, 400, 900])
        self.assertFalse((self.out / "audio.csv").exists())
        with self.assertRaises(FileExistsError):
            scan(self.source, self.out)


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.profile = json.loads((SKILL / "references/example.json").read_text(encoding="utf-8"))

    def test_new_duration(self):
        plan = project(self.profile, 12000)
        opening, reveal, title, hold = plan["events"]
        self.assertEqual(opening["end_ms"], reveal["start_ms"])
        self.assertEqual(reveal["cue_ms"], 2360)
        self.assertEqual(title["end_ms"] - title["start_ms"], 240)
        self.assertEqual(hold["end_ms"], 12000)
        self.assertEqual(self.profile["duration_ms"], 6000)

    def test_short_hold(self):
        with self.assertRaisesRegex(ValueError, "S03"):
            project(self.profile, 3000)

    def test_cue_before_start(self):
        self.profile["events"][0]["cue_offset_ms"] = -10
        with self.assertRaisesRegex(ValueError, "sound cue"):
            project(self.profile, 6000)

    def test_duplicate_id(self):
        self.profile["events"][1]["id"] = "S01"
        with self.assertRaisesRegex(ValueError, "duplicate"):
            project(self.profile, 6000)


if __name__ == "__main__":
    unittest.main()
