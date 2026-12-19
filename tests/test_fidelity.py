"""Synthetic checks for optional visual tools. No user media required."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "copy-skills"
sys.path.insert(0, str(SKILL / "scripts"))
try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
except ImportError as error:
    raise unittest.SkipTest("Install Pillow and NumPy for visual tests") from error

from layers import paint, pose, prepare, render
from measure import frame, isolate
from match_font import rank


def font(family):
    if not shutil.which("fc-match"):
        raise unittest.SkipTest("Fontconfig needed for local test fonts")
    return Path(subprocess.check_output(["fc-match", "-f", "%{file}", family], text=True))


class FidelityTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.photo = self.base/"card.png"
        Image.new("RGB", (160, 90), "white").save(self.photo)
        self.bindings = {"photo": self.photo}
        self.recipe = json.loads((SKILL/"references/layers.json").read_text(encoding="utf-8"))

    def test_geometry_in_canvas_coordinates(self):
        im = Image.new("L", (200, 100), 10)
        ImageDraw.Draw(im).rectangle((50, 20, 89, 39), fill=225)
        data, sample = isolate(im, [35, 15, 75, 40], 128, True)
        self.assertEqual(sample.size, (40, 20))
        self.assertEqual((data["center_x"], data["center_y"]), (.35, .3))
        self.assertFalse(data["touches_crop"])
        for box in ([199, 2, 40, 40], [0, 0, 30, 30], [60, 21, 10, 10]):
            with self.assertRaises(ValueError):
                isolate(im, box, 128, True)

    def test_known_type_against_different_family(self):
        real, other = font("DejaVu Sans:style=Bold"), font("DejaVu Serif")
        if real == other:
            self.skipTest("Need two distinct fonts")
        im = Image.new("L", (500, 150), 255)
        ImageDraw.Draw(im).text((10, 10), "Orbit", fill=0, font=ImageFont.truetype(str(real), 78))
        _, sample = isolate(im, [0, 0, *im.size], 128)
        best, second = rank(sample, "Orbit", [other, real])
        self.assertEqual(best[0]["font"], str(real))
        self.assertLess(best[0]["distance"], second[0]["distance"])

    def test_shift_only_inside_one_band_and_interval(self):
        layer = {"asset": "photo", "start_ms": 100, "end_ms": 200,
                 "keys": [{"ms": 0, "height": .5, "shift": .2, "band_y": .4, "band_h": .2}],
                 "aspect": 1}
        baked = prepare(layer, self.bindings)
        im = Image.new("RGBA", (100, 100), "black")
        for t in (99, 200):
            paint(im, layer, baked, t)
            self.assertEqual(np.asarray(im)[:, :, 0].max(), 0)
        paint(im, layer, baked, 100)
        self.assertEqual([im.getpixel(xy)[0] for xy in [(25, 40), (25, 50), (80, 50), (80, 60)]],
                         [255, 0, 255, 0])

    def test_key_validation_and_holds(self):
        track = self.recipe[0]
        self.assertAlmostEqual(pose(track["keys"], 150, "smooth")["shift"], .06)
        self.assertEqual(pose(track["keys"], 401, "linear")["shift"], 0)
        track["keys"][1]["unknown_fx"] = 1
        with self.assertRaises(ValueError):
            prepare(track, self.bindings)

    def make_base(self):
        base = self.base/"base.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i",
                        "color=black:s=320x240:r=30:d=1", "-f", "lavfi", "-i",
                        "sine=f=700:d=1", "-c:a", "aac", "-c:v", "libx264", str(base)],
                       check=True)
        return base

    def test_encoded_card_caption_and_audio(self):
        self.bindings["title"] = font("DejaVu Sans")
        base, out = self.make_base(), self.base/"new.mp4"
        render(base, self.recipe, self.bindings, out)
        with self.assertRaises(FileExistsError):
            render(base, self.recipe, self.bindings, out)
        specs = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                    "stream=nb_frames,codec_name", "-of", "json", str(out)]))["streams"]
        self.assertEqual(specs[0]["nb_frames"], "30")
        self.assertEqual(specs[1]["codec_name"], "aac")
        self.assertLess(frame(out, 0).getpixel((160, 120)), 60)
        im = frame(out, 20)
        data, _ = isolate(im, (50, 30, 220, 156), 128, True)
        self.assertEqual(data["box_xywh"], [100, 60, 120, 120])
        self.assertGreater(im.crop((80, 187, 240, 210)).getextrema()[1], 180)

    def test_missing_asset_and_invisible_layer(self):
        base, out = self.make_base(), self.base/"bad.mp4"
        with self.assertRaises(KeyError):
            render(base, self.recipe, self.bindings, out)
        self.recipe[0].update(start_ms=1, end_ms=2, keys=[{"ms": 0, "height": .5}])
        with self.assertRaisesRegex(ValueError, "shorter"):
            render(base, self.recipe[:1], self.bindings, out)
        self.assertFalse(out.exists())
