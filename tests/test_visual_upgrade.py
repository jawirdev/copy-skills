"""Synthetic font evidence, path animation, graphic efficiency and sampling checks."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SKILL=Path(__file__).resolve().parents[1]/"skills"/"copy-skills"
sys.path.insert(0,str(SKILL/"scripts"))
from font_review import review,load_samples
from graphics import erode_binary,path_mask,local_effects,primitive
from layers import prepare,render
from measure import frame
from render_audit import audit as audit_video
from asset_quality import audit


def font(family):
    if not shutil.which("fc-match"):
        raise unittest.SkipTest("Need fontconfig")
    return Path(subprocess.check_output(["fc-match","-f","%{file}",family],text=True))


def sample(word,face,clip=False):
    im=Image.new("L",(480,120),255)
    ImageDraw.Draw(im).text((15,5),word,font=ImageFont.truetype(str(face),64),fill=0)
    if clip:
        ImageDraw.Draw(im).line((0,0,0,30),fill=0,width=1)
    return {"id":word,"text":word,"box":[0,0,480,120]},im


class VisualUpgradeTests(unittest.TestCase):
    def test_multisample_known_font_and_clipped_rejection(self):
        real,other=font("DejaVu Sans:style=Bold"),font("DejaVu Serif")
        self.assertNotEqual(real,other)
        r=review([sample("Orbit",real),sample("Wave",real),sample("Clipped",real,True)],[other,real])
        self.assertEqual(r["status"],"candidate_review_required")
        self.assertEqual(r["ranking"][0]["font"],str(real))
        self.assertEqual(r["distinct_strings"],2)
        self.assertEqual(r["rejected_samples"],[{"id":"Clipped","reason":"ink_touches_crop"}])

    def test_repeated_word_insufficient(self):
        real,other=font("DejaVu Sans"),font("DejaVu Serif")
        a,im=sample("Orbit",real)
        r=review([(a,im),(dict(a,id="second"),im)],[real,other])
        self.assertEqual(r["status"],"insufficient_evidence")

    def test_manifest_stills(self):
        real,other=font("DejaVu Sans"),font("DejaVu Serif")
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            s=[]
            for word in ("Orbit","Wave"):
                entry,im=sample(word,real)
                p=d/(word+".png")
                im.save(p)
                s.append(dict(entry,path=p.name))
            loaded,fonts=load_samples({"samples":s,"fonts":[str(real),str(other)]},d,[real.parent,other.parent])
            self.assertEqual(review(loaded,fonts)["ranking"][0]["font"],str(real))
            with self.assertRaises(ValueError):
                load_samples({"samples":s,"fonts":[str(real),str(real)]},d,[real.parent,other.parent])

    def test_erosion_matches_reference(self):
        # Independent brute-force square neighborhood, including image edges.
        data=np.zeros((13,17),dtype=np.uint8)
        data[1:12,2:16]=255
        data[4:6,8:10]=0
        for radius in (1,2,4):
            p=np.pad(data,radius)
            expected=np.array([[p[y:y+2*radius+1,x:x+2*radius+1].min()
                                for x in range(data.shape[1])] for y in range(data.shape[0])],dtype=np.uint8)
            np.testing.assert_array_equal(np.asarray(erode_binary(Image.fromarray(data),radius)),expected)
        im,_=primitive({"kind":"ellipse","fill":"#ff0000","stroke":"#ffffff","stroke_width":.1})
        self.assertEqual(im.getpixel((512,512)),(255,0,0,255))
        self.assertEqual(im.getpixel((512,0)),(255,255,255,255))
        self.assertEqual(im.getpixel((0,0))[3],0)

    def test_path_preserves_alpha_and_pen_lift(self):
        p={"width":.08,"strokes":[[[.1,.2],[.4,.2]],[[.6,.8],[.9,.8]]]}
        im=Image.new("RGBA",(100,100),(255,255,255,128))
        zero=path_mask(im.size,p,0)
        self.assertIsNone(zero.getbbox())
        mid=local_effects(im.copy(),{"path_progress":.5},reveal_path=p)
        full=local_effects(im.copy(),{"path_progress":1},reveal_path=p)
        self.assertEqual(mid.getpixel((20,20))[3],128)
        self.assertEqual(mid.getpixel((80,79))[3],0)
        self.assertEqual(full.getpixel((80,79))[3],128)
        self.assertEqual(full.getpixel((50,50))[3],0)
        self.assertEqual(im.getpixel((50,50))[3],128)

    def test_direction_and_validation(self):
        im=Image.new("RGBA",(100,100),"white")
        for direction,shown,hidden in (("right",(80,50),(20,50)),("top",(50,20),(50,80)),
                                       ("bottom",(50,80),(50,20))):
            out=local_effects(im.copy(),{"reveal":.5},direction)
            self.assertEqual(out.getpixel(shown)[3],255)
            self.assertEqual(out.getpixel(hidden)[3],0)
        layer={"id":"a","start_ms":0,"end_ms":1000,"graphic":{"kind":"rect","fill":"#ffffff"},
               "keys":[{"ms":0,"height":.5,"path_progress":0}]}
        with self.assertRaises(ValueError):
            prepare(layer,{})

    def test_encoded_path_reveal(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            base,out=d/"base.mp4",d/"out.mp4"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-f","lavfi","-i",
                            "color=black:s=160x90:r=10:d=1","-c:v","libx264",str(base)],check=True)
            layers=[{"id":"path","start_ms":0,"end_ms":1000,
                     "graphic":{"kind":"rect","aspect":2,"fill":"#ffffff"},
                     "reveal_path":{"width":.1,"strokes":[[[.1,.5],[.9,.5]]]},
                     "keys":[{"ms":0,"height":.5,"path_progress":0},
                             {"ms":800,"height":.5,"path_progress":1}]}]
            render(base,layers,{},out)
            first,mid,last=[frame(out,i) for i in (0,4,9)]
            self.assertLess(first.getextrema()[1],15)
            self.assertGreater(mid.getpixel((60,45)),180)
            self.assertLess(mid.getpixel((100,45)),30)
            self.assertGreater(last.getpixel((100,45)),180)
            self.assertLess(last.getpixel((80,10)),15)
            self.assertEqual(audit_video(out,{"width":160,"height":90,"fps":10,"frames":10,"audio":"absent"})["status"],
                             "technical_checks_passed")

    def test_raster_sampling(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"image.png"
            Image.new("RGB",(512,512)).save(p)
            r=audit(p,[0,0,512,512],[1024,1024],1.5)
            self.assertEqual(r["enlargement_x"],3)
            self.assertEqual(r["status"],"enlargement_review_required")
            self.assertEqual(audit(p,[0,0,512,512],[256,256])["status"],"no_enlargement_detected")
            with self.assertRaises(ValueError):
                audit(p,[0,0,513,512],[256,256])
