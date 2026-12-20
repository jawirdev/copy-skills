"""Regression checks for bounded per-job reuse and verified output."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"skills/copy-skills/scripts"))
import audio
import finish
import font_review
import layers
import match_font
import measure


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", *map(str, args)], check=True)


class ReviewTests(unittest.TestCase):
    def test_batch_matches_individual_frames_with_gaps_and_duplicates(self):
        with TemporaryDirectory() as tmp:
            d = Path(tmp)
            path = d/"input.mp4"
            ff("-f", "lavfi", "-i", "testsrc2=s=160x90:r=10:d=1",
               "-vf", "setpts='PTS+gte(N,4)*3'", "-fps_mode", "vfr", "-c:v", "libx264", path)
            indices = [8, 2, 8, 4]
            rows = [dict(id=str(i), path=path.name, text="Type", box=[0, 0, 10, 10], frame=n)
                    for i,n in enumerate(indices)]
            fonts = ["/usr/share/fonts/truetype/dejavu/DejaVu"+f+".ttf" for f in ("Sans","Serif")]
            with patch("font_review.frames", wraps=measure.frames) as batch:
                loaded, _ = font_review.load_samples(dict(samples=rows, fonts=fonts), d, [Path(fonts[0]).parent])
                batch.assert_called_once()
            for (row, image), n in zip(loaded, indices):
                self.assertEqual(row["frame"], n)
                self.assertEqual(image.tobytes(), measure.frame(path, n).tobytes())
            with self.assertRaisesRegex(ValueError, "outside"):
                measure.frames(path, [0, 20])

    def test_threshold_trials_keep_independent_scores(self):
        paths = [Path("/usr/share/fonts/truetype/dejavu/DejaVu"+f+".ttf") for f in ("Sans","Serif")]
        ink = match_font.lettering(paths[0], "Orbit", 0)
        masks = [ink, ink.resize((90, 41)), ink.resize((120, 41))]
        with patch("match_font.lettering", wraps=match_font.lettering) as glyphs:
            combined = match_font.rank_many(masks, "Orbit", paths)
            self.assertEqual(glyphs.call_count, 10)
        for mask, result in zip(masks, combined):
            self.assertEqual([x for x,_ in result], [x for x,_ in match_font.rank(mask, "Orbit", paths)])


class LayerTests(unittest.TestCase):
    def test_reuse_only_translation_and_isolate_renders(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"source.png"
            recipe = dict(id="one", asset="art", start_ms=20, end_ms=500, radius=.2,
                          keys=[dict(ms=t, height=.4, x=x, angle=angle, opacity=.7)
                                for t,x,angle in [(0,.1,1), (200,.6,1), (400,.6,35)]])
            results = []
            for color in ("red", "blue"):
                Image.new("RGBA", (64,64), color).save(path)
                images = {}
                baked = layers.prepare(recipe, {"art":path}, images)
                other = layers.prepare(dict(recipe, aspect=1.5), {"art":path}, images)
                self.assertIs(baked[0], other[0])
                self.assertNotEqual(baked[1], other[1])
                draw = layers.composite([recipe], [baked], 120, 80)
                buf = bytes(120*80*3)
                self.assertIs(draw(buf, 0), buf)
                for t in (20, 120, 220, 320, 420):
                    expected = Image.new("RGBA", (120, 80), "black")
                    layers.paint(expected, recipe, baked, t)
                    with patch("layers._sprite", wraps=layers._sprite) as effect:
                        out = draw(buf, t)
                        self.assertEqual(effect.call_count, int(t not in (120,220)))
                    self.assertEqual(out, expected.convert("RGB").tobytes())
                self.assertIs(draw(buf, 500), buf)
                results.append(out)
            self.assertNotEqual(*results)

    def test_oversized_sprite_not_retained(self):
        layer = dict(id="x", start_ms=0, end_ms=500, keys=[dict(ms=0, height=2)])
        draw = layers.composite([layer], [(Image.new("RGBA",(8,8)),1)], 16, 16)
        with patch("layers._sprite", wraps=layers._sprite) as build:
            for t in range(3):
                draw(bytes(768), t)
            self.assertEqual(build.call_count, 3)

    def test_tiled_effects_match_full_arrays(self):
        h, w = 395, 511
        raw = np.random.default_rng(8).integers(0, 256, (h,w,4), dtype=np.uint8)
        sprite = layers._sprite(h, {}, (Image.fromarray(raw), w/h),
                                dict(height=1, sweep=.49, shine=.6))
        y,x = np.ogrid[:h,:w]
        amount = np.clip((.49-(x/w+y/h)*.5)*20+.5, 0, 1)
        raw[:,:,:3] = raw[:,:,:3]*(1-.85*amount[:,:,None])
        strength = np.exp(-.5*((((x+.5)/w+(y+.5)/h)*.5-.6)/.08)**2)*.35
        raw[:,:,:3] = np.rint(raw[:,:,:3]+(255-raw[:,:,:3])*strength[:,:,None]).astype(np.uint8)
        np.testing.assert_array_equal(np.asarray(sprite), raw)

    def test_stall_interrupts_pipe_and_reaps_workers(self):
        cmd = [sys.executable, "-c", "import time; time.sleep(10)"]
        with subprocess.Popen(cmd, stdout=subprocess.PIPE) as p, subprocess.Popen(cmd) as q:
            with self.assertRaises(TimeoutError):
                with layers._watch_pipes((p,q), .1):
                    p.stdout.read(1)
            for proc in (p,q):
                self.assertNotEqual(proc.wait(timeout=3), 0)

    def test_bad_stall_limit(self):
        for value in (0, True, 86401):
            with self.assertRaises(ValueError):
                layers.render(None, [], {}, None, value)


class MixTests(unittest.TestCase):
    def test_combined_decode_matches_independent_meter_and_hash(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"av.mp4"
            ff("-f", "lavfi", "-i", "testsrc2=s=160x90:r=10:d=1",
               "-f", "lavfi", "-i", "sine=frequency=432:duration=1",
               "-c:v", "libx264", "-c:a", "aac", p)
            levels, digest = finish.decode_check(p, meter=True, hash_frames=True)
            self.assertEqual(levels, audio.measure(p)["measurements"])
            self.assertEqual(digest, finish.video_hash(p))
            self.assertTrue(digest.startswith("SHA256="))
            self.assertEqual(finish.verify(p, max_peak=-50)["status"], "fail")

    def test_deduplicate_only_identical_slices_and_detect_change(self):
        with TemporaryDirectory() as tmp:
            d = Path(tmp)
            base, wav = d/"b.mp4", d/"a.wav"
            ff("-f","lavfi","-i","color=black:s=160x90:r=20:d=1","-c:v","libx264",base)
            ff("-f","lavfi","-i","sine=frequency=880:duration=1",wav)
            plan = dict(version=1, duration_ms=1000, cues=[
                dict(id=str(i), asset="a", duration_ms=length, source_in_ms=offset,
                     gain_db=-6-i, start_ms=i*200)
                for i,(length,offset) in enumerate([(200,0),(200,0),(200,50),(100,50)])])
            with patch("finish.extract", wraps=finish.extract) as extract:
                finish.mix(base, plan, {"a":wav}, d/"done.mp4")
                self.assertEqual(extract.call_count, 3)
            original = finish.extract

            def change(*args):
                original(*args)
                with wav.open("ab") as f:
                    f.write(b"\0")

            with patch("finish.extract", side_effect=change), self.assertRaisesRegex(ValueError, "changed"):
                finish.mix(base, plan, {"a":wav}, d/"bad.mp4")
            self.assertFalse((d/"bad.mp4").exists())
            self.assertFalse(list(d.rglob("*.f32")))
