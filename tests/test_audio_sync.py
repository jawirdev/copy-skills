"""Timing, evidence and mix regressions. All assets are synthesized locally."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "copy-skills" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from audio import cue_report, sync
from beats import analyze, SR
from finish import duck, mix, validate, streams


def pair(**changes):
    return dict({"id": "motion", "phase": "peak", "audio_ms": 500,
                 "visual_frame": 15, "evidence": "reviewed"}, **changes)


def plan(*pairs, **changes):
    return dict({"frames": 60, "fps": 30, "audio_origin_ms": 0,
                 "tolerance_ms": 10, "cues": list(pairs)}, **changes)


class CueTests(unittest.TestCase):
    def test_nearest_is_not_the_intended_pair(self):
        old = sync([300, 500], [300, 333.333])
        self.assertEqual([r["nearest_audio_ms"] for r in old["anchor_pairs"]], [300, 300])
        new = cue_report(plan(pair(id="entry", audio_ms=300, visual_frame=9, phase="start"),
                              pair(visual_frame=10)))
        self.assertEqual(new["status"], "review_required")
        self.assertEqual(new["cues"][1]["shift_frames"], 5)
        self.assertAlmostEqual(new["cues"][1]["error_ms"], 166.667, places=3)

    def test_rational_fps_offset_and_shared_audio(self):
        cues = [pair(id="open", phase="start", audio_ms=901, offset_ms=0, visual_frame=30),
                pair(id="land", phase="end", audio_ms=901, offset_ms=-100.1, visual_frame=33)]
        report = cue_report(plan(*cues, fps="30000/1001", audio_origin_ms=100, tolerance_ms=0))
        self.assertEqual(report["status"], "within_tolerance")
        self.assertEqual(report["cues"][1]["audio_minus_visual_ms"], -100.1)

    def test_boundaries_and_unreachable_grid(self):
        for cue in [pair(audio_ms=15, visual_frame=0), pair(audio_ms=1998, visual_frame=59),
                    pair(audio_ms=0, offset_ms=10), pair(audio_ms=1990, offset_ms=-20)]:
            result = cue_report(plan(cue))
            self.assertEqual(result["cues"][0]["status"], "replan")
        self.assertIsNone(result["cues"][0]["nearest_frame"])
        late = cue_report(plan(pair(audio_ms=1998, visual_frame=59), tolerance_ms=32))
        self.assertEqual(late["cues"][0]["nearest_frame"], 59)

    def test_untrusted_plans(self):
        for p in [plan(), plan(pair(), pair()), plan(pair(phase="missing")),
                  plan(pair(evidence="verified")), plan(pair(audio_ms=float("nan"))),
                  plan(pair(visual_frame=True)), plan(pair(visual_frame=60)),
                  plan(pair(audio_ms=2000)), plan(pair(foo=3)), plan(pair(), audio_origin_ms=None),
                  plan(pair(), fps="30/0"), plan(pair(), tolerance_ms=-1)]:
            with self.subTest(p=p), self.assertRaises(ValueError):
                cue_report(p)

    def test_reanchor_to_new_soundtrack_on_decoded_output(self):
        # Keep the target audio fixed. Start with a flash from another timeline.
        with tempfile.TemporaryDirectory() as tmp:
            def render(frame):
                path = Path(tmp)/f"{frame}.mp4"
                ff("-f", "lavfi", "-i", "color=black:s=160x90:r=30:d=2",
                   "-f", "lavfi", "-i", "sine=frequency=960:sample_rate=48000:duration=0.1",
                   "-af", "adelay=700:all=1,apad=whole_len=96000",
                   "-vf", f"drawbox=color=white:t=fill:enable='eq(n,{frame})'",
                   "-c:v", "libx264", "-c:a", "aac", path)
                video = np.frombuffer(ff("-i", path, "-pix_fmt", "gray", "-f", "rawvideo", "-"),
                                      np.uint8).reshape((-1, 160*90))
                audio = np.frombuffer(ff("-i", path, "-ar", "48000", "-f", "f32le", "-"), "<f4")
                flash = int(np.argmax(video.mean(axis=1)))
                attack = next(t for t in range(0, 2000, 10)
                              if np.mean(audio[t*48:(t+10)*48]**2) > .001)
                return cue_report(plan(pair(audio_ms=attack, visual_frame=flash, phase="start")))

            first = render(18)["cues"][0]
            self.assertEqual((first["error_ms"], first["shift_frames"]), (100, 3))
            corrected = render(first["nearest_frame"])
            self.assertEqual(corrected["status"], "within_tolerance")
            self.assertEqual(corrected["cues"][0]["error_ms"], 0)

    def test_cli_estimates_never_pass_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp)/"input.json", Path(tmp)/"output.json"
            src.write_text(json.dumps(plan(pair(evidence="candidate"))))
            cmd = [sys.executable, str(SCRIPTS/"audio.py"), "cues", str(src), str(dst), "--check"]
            self.assertEqual(subprocess.run(cmd).returncode, 1)
            self.assertEqual(json.loads(dst.read_text())["cues"][0]["status"], "review_evidence")
            old = dst.read_bytes()
            src.write_text(json.dumps(plan(pair())))
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(dst.read_bytes(), old)
            dst.unlink()
            subprocess.run(cmd, check=True)


def tempo_fixture():
    rng = np.random.default_rng(7)
    samples = np.zeros(18 * SR, np.float32)
    for start, bpm, amplitude in [(0, 100, .1), (6, 150, .3)]:
        for t in np.arange(start + .25, start + 6, 60 / bpm):
            i = round(t * SR)
            samples[i:i+220] = rng.normal(0, amplitude, 220) * np.hanning(220)
    return samples


class LocalRhythmTests(unittest.TestCase):
    def test_tempo_change_shared_envelope_and_absolute_time(self):
        import librosa
        samples = tempo_fixture()
        with patch.object(librosa.onset, "onset_strength", wraps=librosa.onset.onset_strength) as compute:
            report = analyze(samples, 6)
            self.assertEqual(compute.call_count, 1)
        a, b, quiet = report["windows"]
        for w, expected in ((a, 100), (b, 150)):
            self.assertAlmostEqual(w["tempo_bpm_estimate"], expected, delta=4)
            self.assertGreater(w["pulse_correlation"], .5)
            self.assertTrue(w["beat_candidates_ms"])
            for t in w["beat_candidates_ms"] + w["onset_candidates_ms"]:
                self.assertTrue(w["start_ms"] <= t < w["end_ms"])
        self.assertGreater(b["rms_dbfs"], a["rms_dbfs"] + 6)
        self.assertIsNone(quiet["tempo_bpm_estimate"])
        self.assertIsNone(quiet["rms_dbfs"])
        self.assertFalse(quiet["beat_candidates_ms"])
        self.assertEqual(len(report["onset_strengths"]), len(report["onset_candidates_ms"]))
        for key, value in analyze(samples).items():
            self.assertEqual(report[key], value)

    def test_tail_and_invalid_windows(self):
        short = analyze(tempo_fixture()[:5*SR], 4)["windows"][-1]
        self.assertIsNone(short["tempo_bpm_estimate"])
        self.assertEqual(short["end_ms"], 5000)
        for seconds in (0, 3, 31, True, 6.1):
            with self.assertRaises(ValueError):
                analyze(np.zeros(100), seconds)


def ff(*args):
    return subprocess.check_output(["ffmpeg", "-nostdin", "-v", "error", "-n", *map(str, args)])


def mix_plan():
    return {"version": 1, "duration_ms": 2000,
            "cues": [{"id": name, "asset": name, "start_ms": start, "duration_ms": duration}
                     for name, start, duration in [("bed", 0, 2000), ("key", 400, 700), ("fx", 700, 100)]],
            "ducking": {"key_ids": ["key"], "bed_ids": ["bed"], "ratio": 5,
                        "threshold_db": -36, "attack_ms": 10, "release_ms": 100}}


class DuckingTests(unittest.TestCase):
    def test_reject_ambiguous_groups_and_filter_injection(self):
        for fields in ({"key_ids": []}, {"bed_ids": ["unknown"]}, {"bed_ids": ["key"]},
                       {"key_ids": ["key", "key"]}, {"threshold_db": -61}, {"attack_ms": False},
                       {"ratio": float("nan")}, {"release_ms": 9001}, {"graph": "custom"},
                       {"ratio": "4,volume=2"}):
            p = mix_plan()
            p["ducking"].update(fields)
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                validate(p)

    def test_shifted_mix_is_not_published(self):
        def shifted(path):
            video, audio = streams(path)
            if audio:
                audio[0]["start_time"] = "0.080"
            return video, audio

        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            base, tone, output = d/"base.mp4", d/"tone.wav", d/"result.mp4"
            ff("-f", "lavfi", "-i", "color=black:s=160x90:r=30:d=2", "-c:v", "libx264", base)
            ff("-f", "lavfi", "-i", "sine=frequency=400:sample_rate=48000:duration=2", tone)
            p = mix_plan()
            # Labels must be independent of user-supplied IDs.
            p["cues"][2]["id"] = "special;[x]"
            p["ducking"]["key_ids"].append("special;[x]")
            with patch("finish.streams", side_effect=shifted), self.assertRaisesRegex(
                    ValueError, "start at zero"):
                mix(base, p, dict.fromkeys(["key", "bed", "fx"], tone), output)
            self.assertFalse(output.exists())

    def test_truncated_compressor_output_is_not_published(self):
        def shortened(graph, spec, labels, samples):
            outputs = duck(graph, spec, labels, samples)
            graph.append("[ducked]atrim=end_sample=48000[short]")
            return ["[short]" if x == "[ducked]" else x for x in outputs]

        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            base, tone, output = d/"base.mp4", d/"tone.wav", d/"result.mp4"
            ff("-f", "lavfi", "-i", "color=black:s=160x90:r=30:d=2", "-c:v", "libx264", base)
            ff("-f", "lavfi", "-i", "sine=frequency=400:sample_rate=48000:duration=2", tone)
            with patch("finish.duck", side_effect=shortened), self.assertRaisesRegex(
                    ValueError, "audio duration"):
                mix(base, mix_plan(), dict.fromkeys(["key", "bed", "fx"], tone), output)
            self.assertFalse(output.exists())

    def test_encoded_mix_recovery_and_flash_sync(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            base = d/"base.mp4"
            ff("-f", "lavfi", "-i", "color=black:s=160x90:r=30:d=2",
               "-vf", "drawbox=color=white:t=fill:enable='eq(n,21)'", "-c:v", "libx264", base)
            assets = {}
            for name, freq in (("bed", 400), ("key", 1200), ("fx", 2600)):
                assets[name] = d/(name+".wav")
                ff("-f", "lavfi", "-i", f"sine=frequency={freq}:sample_rate=48000:duration=2",
                   assets[name])
            p = mix_plan()
            active = d/"active.mp4"
            report = mix(base, p, assets, active)
            self.assertTrue(report["decoded_video_unchanged"])
            self.assertLessEqual(report["audio_levels"]["true_peak_dbfs"], -1)
            p.pop("ducking")
            plain = d/"plain.mp4"
            mix(base, p, assets, plain)

            def decode(path):
                return np.frombuffer(ff("-i", path, "-ac", "1", "-ar", "48000",
                                        "-f", "f32le", "-"), "<f4")

            def tone(samples, start, end, freq):
                v = samples[start*48:end*48]
                return abs(np.fft.rfft(v)[round(freq * len(v)/48000)]) * 2 / len(v)

            before, after = decode(plain), decode(active)
            for start, end, freq in [(100, 300, 400), (1600, 1900, 400),
                                     (710, 790, 1200), (710, 790, 2600)]:
                ref = tone(before, start, end, freq)
                self.assertGreater(ref, .05)
                self.assertAlmostEqual(tone(after, start, end, freq)/ref, 1, delta=.04,
                                       msg=f"{freq} Hz at {start}–{end} ms")
            self.assertLess(tone(after, 710, 790, 400)/tone(before, 710, 790, 400), .5)
            frames = np.frombuffer(ff("-i", active, "-pix_fmt", "gray", "-f", "rawvideo", "-"),
                                   np.uint8).reshape((-1, 160*90))
            flash = int(np.argmax(frames.mean(axis=1)))
            attack = next(t for t in range(0, 2000, 10) if tone(after, t, t+10, 2600) > .05)
            self.assertEqual((flash, attack), (21, 700))
            self.assertEqual(cue_report(plan(pair(audio_ms=attack, visual_frame=flash,
                                                   phase="start")))["status"], "within_tolerance")
