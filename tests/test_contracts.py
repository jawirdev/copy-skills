"""Cross-script contracts and failure paths during the feature freeze."""
from fractions import Fraction
from http.client import IncompleteRead
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[1] / "skills" / "copy-skills"
sys.path.insert(0, str(SKILL / "scripts"))
import audio
import check_update
import external_render
import finish
import layers
import media_contract as media
import render_audit
import retime
import roughcut


def example(stem):
    return json.loads((SKILL / "references" / (stem + ".json")).read_bytes())


def shot(ms=2000):
    return dict(target_ms=ms, events=[dict(id="S1", start_ms=0, end_ms=ms)])


class ContractTests(unittest.TestCase):
    def test_clock_limits(self):
        for value in (1, "1/1", 120, "240/2", "30000/1001"):
            self.assertEqual(roughcut.frame_rate(str(value)), render_audit.rate(value))
        for value in (121, "121/1", "1/2", 0, False, 30.0, "1/0"):
            for parse in (roughcut.frame_rate, render_audit.rate):
                with self.subTest(rate=value), self.assertRaises(ValueError):
                    parse(value)
        fps = media.rate("30000/1001")
        media.timeline(fps, 17982)
        media.timeline(media.rate(60), 36000)
        for rate, frames in ((fps, 17983), (120, 36001), (30, True)):
            with self.assertRaises(ValueError):
                media.timeline(rate, frames)
        media.dimensions(4320, 7680, even=True)
        for dims in [(7680, 7680), (18, 15), (16.0, 16), (65, 64)]:
            with self.assertRaises(ValueError):
                media.dimensions(*dims, even=True)

    def test_bundled_plans_and_engine_exceptions(self):
        self.assertEqual(finish.validate(example("mix-example"))[0], 2000)
        engine = external_render.validate(example("engine-plan-example"))
        for fps in (61, "30/1"):
            with self.assertRaises(ValueError):
                external_render.validate(dict(engine, fps=fps))
        with self.assertRaises(PermissionError):
            external_render.render(None, engine, None, trusted="false")
        report = audio.cue_report(example("cues-example"))
        self.assertEqual(report["status"], "review_required")
        self.assertEqual(report["cues"][-1]["status"], "review_evidence")

    def test_invalid_profile_and_stale_absolute_cue(self):
        profile = example("example")
        for data in (None, {}, dict(profile, version=True), dict(profile, events=[None]),
                     dict(profile, events=[{}]), dict(profile, events="S1"),
                     dict(profile, events=[dict(profile["events"][0], cue_ms=50)])):
            with self.assertRaises(ValueError):
                retime.project(data, 12000)
        self.assertEqual(retime.project(profile, 12000)["events"][1]["cue_ms"], 2360)

    def test_disallow_ambiguous_bindings(self):
        for bind in (finish.bind, layers.bind):
            with self.assertRaises(ValueError):
                bind(["photo=one.png", "photo=two.png"])
            self.assertEqual(bind(["a=x=y.wav"]), {"a": Path("x=y.wav")})

    def test_manifest_redirect_and_truncated_response(self):
        with self.assertRaises(ValueError):
            check_update.validate(dict(schema=True, skill="copy-skills", version="1.0.0"))
        self.assertIsNone(check_update.NoRedirect().redirect_request(
            None, None, 302, "redirect", {}, "https://example.invalid/"))
        with patch("check_update.build_opener") as build:
            build.return_value.open.side_effect = IncompleteRead(b"partial")
            self.assertEqual(check_update.check(online=True)["status"], "unknown")
            build.assert_called_once_with(check_update.NoRedirect)

    def test_frame_budget_and_orientation(self):
        data = dict(streams=[dict(width=64, height=64, avg_frame_rate="30/1", nb_read_packets="1",
                                  side_data_list=[{"rotation": 90}])],
                    frames=[dict(best_effort_timestamp_time="0")])
        with patch("layers.subprocess.check_output", return_value=json.dumps(data)):
            with self.assertRaisesRegex(ValueError, "rotation"):
                layers.video_info("rotated.mp4")
        del data["streams"][0]["nb_read_packets"]
        with self.assertRaisesRegex(ValueError, "packet count"):
            media.checked_stream(data)
        data["streams"][0]["nb_read_packets"] = str(media.PACKET_LIMIT)
        with self.assertRaisesRegex(ValueError, "budget"):
            media.checked_stream(data)


class PreviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.still = self.base / "still.ppm"
        self.still.write_bytes(b"P6\n64 64\n255\n" + bytes(64*64*3))
        self.out = self.base / "preview.mp4"

    def test_reject_before_encoding(self):
        duplicate = shot()
        duplicate["events"].append(dict(id="S1", start_ms=2000, end_ms=4000))
        duplicate["target_ms"] = 4000
        with patch("roughcut.subprocess.check_output") as encoder:
            for spec in (None, {}, dict(shot(), target_ms=2000.0), duplicate,
                         shot(600001), dict(shot(), events=[None]), dict(shot(), events=[{"id": "S1"}])):
                with self.assertRaises(ValueError):
                    roughcut.render(spec, [self.still] * (2 if spec is duplicate else 1), self.out, 64, 64, 30)
            encoder.assert_not_called()

    def test_dangling_symlink_is_occupied(self):
        target = self.base / "missing.mp4"
        self.out.symlink_to(target)
        with patch("roughcut.subprocess.check_output") as run, self.assertRaises(FileExistsError):
            roughcut.render(shot(), [self.still], self.out, 64, 64, 30)
        run.assert_not_called()
        self.assertTrue(self.out.is_symlink())
        self.assertFalse(target.exists())

    def test_interrupted_short_and_racing_output(self):
        def encoder(cmd, **kwargs):
            Path(cmd[-1]).write_bytes(b"partial")
            if mode == "stalled":
                raise subprocess.TimeoutExpired(cmd, 1800)
            if mode == "race":
                self.out.write_bytes(b"keep")
                return b"frame=60\nprogress=end\n"
            return b"frame=57\nprogress=end\n"

        with patch("roughcut.subprocess.check_output", side_effect=encoder):
            for mode, error in (("stalled", subprocess.TimeoutExpired), ("short", RuntimeError),
                                ("race", FileExistsError)):
                with self.subTest(mode=mode), self.assertRaises(error):
                    roughcut.render(shot(), [self.still], self.out, 64, 64, 30)
                if mode != "race":
                    self.assertFalse(self.out.exists())
                self.assertFalse(any(p.is_dir() for p in self.base.iterdir()))
        self.assertEqual(self.out.read_bytes(), b"keep")

    def test_fractional_preview_layers_mix_and_audit(self):
        fps = "30000/1001"
        spec = dict(width=96, height=96, frames=60, audio="present", fps=fps)
        profile = dict(version=1, duration_ms=2000, rules={}, events=[
            dict(shot()["events"][0], timing="scale")])
        roughcut.render(retime.project(profile, 2002), [self.still], self.out, 96, 96, fps)
        overlay, sound, final = (self.base / f for f in ("layer.mp4", "tone.wav", "final.mp4"))
        layers.render(self.out, example("graphic-layers"), {}, overlay)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", "-f", "lavfi", "-i",
                        "sine=f=440:d=2:r=48000", str(sound)], check=True, timeout=30)
        mix = dict(example("mix-example"), duration_ms=2002)
        result = finish.mix(overlay, mix, {"music": sound, "impact": sound}, final)
        self.assertTrue(result["decoded_video_unchanged"])
        report = render_audit.audit(final, spec)
        self.assertEqual(report["status"], "technical_checks_passed", report)
        self.assertEqual(report["decoded_frames"], 60)
        self.assertEqual(Fraction(report["fps"]), Fraction(fps))
