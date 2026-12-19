"""Checks for graphic construction, protected image fit and local effects."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image
import numpy as np

SKILL = Path(__file__).resolve().parents[1] / "skills" / "copy-skills"
sys.path.insert(0, str(SKILL / "scripts"))
from graphics import primitive, local_effects
from layers import prepare, paint, pose, render


class GraphicsTests(unittest.TestCase):
    def test_rounded_gradient_and_alpha(self):
        im, aspect = primitive({"kind":"rect","aspect":2,"radius":.2,
                                "gradient":{"from":"#ff0000","to":"#0000ff","axis":"x"}})
        self.assertEqual(aspect,2)
        self.assertEqual(im.size,(1024,512))
        self.assertEqual(im.getpixel((0,0))[3],0)
        self.assertGreater(im.getpixel((100,250))[0],im.getpixel((100,250))[2])
        self.assertGreater(im.getpixel((900,250))[2],im.getpixel((900,250))[0])

    def test_polygon_and_border(self):
        im,_ = primitive({"kind":"polygon","fill":"#ff0000","points":[[0,0],[1,0],[.5,1]]})
        self.assertEqual(im.getpixel((512,512)),(255,0,0,255))
        self.assertEqual(im.getpixel((0,1023))[3],0)
        im,_ = primitive({"kind":"rect","fill":"#ff0000","stroke":"#ffffff","stroke_width":.01})
        self.assertEqual(im.getpixel((0,512)),(255,255,255,255))
        self.assertEqual(im.getpixel((512,512)),(255,0,0,255))

    def test_invalid_graphic(self):
        for spec in ({"kind":"svg","fill":"#ffffff"},
                     {"kind":"ellipse","fill":"#fffffg"},
                     {"kind":"rect","aspect":float("nan"),"fill":"#000000"},
                     {"kind":"polygon","fill":"#000000","points":[[0,0],[1,0],[2,1]]}):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                primitive(spec)

    def test_shine_and_reveal(self):
        im = Image.new("RGBA",(100,100),(40,40,40,128))
        bright = local_effects(im.copy(),{"shine":.5,"shine_strength":.8})
        self.assertGreater(bright.getpixel((50,50))[0],180)
        self.assertEqual(bright.getpixel((50,50))[3],128)
        self.assertEqual(im.getpixel((50,50)),(40,40,40,128))
        masked = local_effects(bright,{"reveal":.5})
        self.assertEqual(masked.getpixel((20,50))[3],128)
        self.assertEqual(masked.getpixel((80,50))[3],0)

    def test_contain_preserves_photo_and_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"photo.png"
            data = np.zeros((40,80,3),dtype=np.uint8)
            data[:,:40]=[255,0,0]
            data[:,40:]=[0,0,255]
            Image.fromarray(data).save(path)
            original = path.read_bytes()
            layer={"asset":"photo","start_ms":0,"end_ms":1000,"aspect":1,"fit":"contain",
                   "keys":[{"ms":0,"height":.8}]}
            canvas=Image.new("RGBA",(100,100),"black")
            paint(canvas,layer,prepare(layer,{"photo":path}),0)
            self.assertEqual(canvas.getpixel((20,50))[:3],(255,0,0))
            self.assertEqual(canvas.getpixel((80,50))[:3],(0,0,255))
            self.assertEqual(canvas.getpixel((50,20))[:3],(0,0,0))
            self.assertEqual(path.read_bytes(),original)

    def test_easing(self):
        keys=[{"ms":0,"height":0},{"ms":100,"height":1}]
        self.assertEqual(pose(keys,50,"ease_in")["height"],.125)
        self.assertEqual(pose(keys,50,"ease_out")["height"],.875)
        self.assertEqual(pose(keys,50,"step")["height"],0)
        self.assertEqual(pose(keys,100,"step")["height"],1)

    def test_encoded_graphics_without_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            base,out=Path(tmp)/"base.mp4",Path(tmp)/"out.mp4"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-f","lavfi","-i",
                            "color=black:s=160x90:r=20:d=1","-c:v","libx264",str(base)],check=True)
            layers=json.loads((SKILL/"references/graphic-layers.json").read_text())
            render(base,layers,{},out)
            raw=subprocess.check_output(["ffmpeg","-nostdin","-v","error","-ss","0.5",
                                         "-i",str(out),"-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"])
            image=np.frombuffer(raw,dtype=np.uint8).reshape(90,160,3)
            self.assertGreater(image[45,80].max(),40)
            self.assertLess(image[0,0].max(),10)
            with self.assertRaises(FileExistsError):
                render(base,layers,{},out)
