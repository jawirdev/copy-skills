"""Stage 9A. Exercise incomplete evidence, concurrent edits and stalled jobs."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/copy-skills/scripts"))
import audio
import check_update
import external_render
import finish
import font_review
import media_contract
import motion
import render_audit
import scan


class FreezeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.work = self.root / "project"
        self.work.mkdir()

    def test_manifest_boundaries(self):
        for version in ("1.0.0-rc.", "1.0.0-rc.1+build", "1.0.0-rc.1234567",
                        "1.0.0-rc.-1", "1.0.0-rc.01", "1.0.0-rc.١", "1.0.0-rc.1\n"):
            with self.subTest(version=version), self.assertRaises(ValueError):
                check_update.validate(dict(schema=1, skill="copy-skills", version=version))
        with self.assertRaises(ValueError):
            check_update.decode(b'{"schema":1,"skill":"copy-skills","version":"1.0.0","version":"2.0.0"}')
        self.assertEqual(check_update.check(self.work)["status"], "unknown")

    def test_scan_evidence(self):
        metadata = self.work / "scan.json"
        windows = self.work / "audio.csv"
        metadata.write_text('{"audio_index":null,"audio_windows":0}')
        self.assertEqual(audio.onsets(self.work)["audio_status"], "absent")
        windows.write_text("time_ms,rms_dbfs\n0,-45\n10,-10\n")
        valid = dict(audio_index=1, origin_us=0, audio_windows=2)
        for bad in ({}, dict(valid, audio_index=None), dict(valid, audio_index=False),
                    dict(valid, origin_us="0"), dict(valid, audio_windows=True),
                    dict(valid, audio_windows=200), dict(valid, audio_windows=1)):
            metadata.write_text(json.dumps(bad))
            with self.subTest(meta=bad), self.assertRaises(ValueError):
                audio.onsets(self.work)
        metadata.write_text(json.dumps(valid))
        self.assertEqual(audio.onsets(self.work)["candidates"][0]["time_ms"], 10)
        windows.write_text("time_ms,rms_dbfs\n")
        with self.assertRaises(ValueError):
            audio.onsets(self.work)

    def test_changed_scan_has_no_completion_record(self):
        source = self.work / "input.mp4"
        source.touch()
        out = self.work / "result"
        def blocks(*args):
            source.write_bytes(b"new")
            yield {"pts": 0, **{"lavfi.signalstats."+k+"DIF": 0 for k in "YUV"}}
        with patch("scan.subprocess.check_output", return_value=b'{"streams":[{"index":0,"codec_type":"video"}]}'), \
             patch("scan.blocks", side_effect=blocks), self.assertRaisesRegex(ValueError, "changed"):
            scan.scan(source, out)
        self.assertFalse((out / "scan.json").exists())

    def test_watchdog_reaps_stalled_decoder(self):
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(8)"],
                                 stdout=subprocess.PIPE, text=True)
        with patch("scan.subprocess.Popen", return_value=child), \
             patch("scan.watch_pipes", side_effect=lambda ps, s: media_contract.watch_pipes(ps, .05)), \
             self.assertRaises(TimeoutError):
            list(scan.blocks("unused", 0, "metadata"))
        self.assertIsNotNone(child.poll())
        self.assertTrue(child.stdout.closed)

    def test_scoped_paths(self):
        outside = self.root / "assets"
        outside.mkdir()
        file = outside / "type.ttf"
        file.touch()
        link = self.work / "link.ttf"
        link.symlink_to(file)
        for name in ("../assets/type.ttf", str(file), link.name, "//share/file", "file:demo"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                media_contract.manifest_path(self.work, name)
        self.assertEqual(media_contract.manifest_path(self.work, link.name, [outside]), file)
        with self.assertRaisesRegex(ValueError, "outside"):
            font_review.load_samples(dict(samples=[], fonts=[str(file), "two.ttf"]), self.work)
        frames = [dict(path="ok.png", time_ms=0), dict(path=link.name, time_ms=20)]
        with patch("motion.gray") as read, self.assertRaisesRegex(ValueError, "outside"):
            motion.sequence(dict(frames=frames), self.work)
        read.assert_not_called()

    def test_part_changes_while_next_decodes(self):
        plan = dict(width=96, height=96, fps=24, frames=48, audio="absent")
        entries = [dict(id=str(i), start=i*24, end=(i+1)*24, path=f"{i}.mp4",
                        exit_code=0, revision="r") for i in range(2)]
        spec = dict(plan=plan, revision="r", parts=entries)
        first, second = (self.work / p["path"] for p in entries)
        first.touch()
        os.link(first, second)
        with self.assertRaisesRegex(ValueError, "reuse"):
            render_audit.parts(spec, self.work)
        second.unlink()
        second.touch()
        def inspect(path, *args, **kwargs):
            if path == second:
                first.write_bytes(b"changed")
            return dict(status="technical_checks_passed", issues=[], stream_signature={})
        with patch("render_audit.audit", side_effect=inspect):
            report = render_audit.parts(spec, self.work)
        self.assertEqual(report["retry_ranges"], [dict(id="0", start=0, end=24)])
        self.assertEqual(report["parts"][0]["issues"], ["part_changed_during_batch"])
        entries[0]["path"] = "../other.mp4"
        with self.assertRaisesRegex(ValueError, "outside"):
            render_audit.parts(spec, self.work)

    def test_changed_video_fails_verification(self):
        path = self.work / "clip.mp4"
        path.touch()
        def decode(*args):
            path.write_bytes(b"new")
            return None, ""
        stream = dict(width=96, height=96, duration="2.000")
        with patch("finish.streams", return_value=([stream], [])), \
             patch("finish.decode_check", side_effect=decode):
            self.assertEqual(finish.verify(path)["status"], "fail")

    def test_external_child_environment_and_timeout(self):
        with patch.dict(os.environ, {"COPY_SKILLS_TEST_ONLY": "inert"}):
            output = external_render.run([sys.executable, "-c",
                "import os; print('COPY_SKILLS_TEST_ONLY' in os.environ)"], self.work, 10, capture=True)
        self.assertEqual(output.strip(), b"False")
        with self.assertRaises(subprocess.TimeoutExpired):
            external_render.run([sys.executable, "-c", "import time; time.sleep(8)"],
                                self.work, .05, capture=True)
