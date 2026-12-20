"""Exercise a real platform wheel and a Unicode image path without FFmpeg."""
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"skills/copy-skills/scripts"))
from asset_quality import audit


class NativeImageTests(unittest.TestCase):
    def test_png_scale(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"素材 café.png"
            Image.new("RGB", (96, 64), "teal").save(path)
            with Image.open(path) as im:
                self.assertEqual(im.getpixel((32, 20)), (0, 128, 128))
            for zoom, status in [(1, "no_enlargement_detected"), (2, "enlargement_review_required")]:
                self.assertEqual(audit(path, [0, 0, 96, 64], [96, 64], zoom)["status"], status)
