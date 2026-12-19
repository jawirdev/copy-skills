"""Check raster source sampling for an explicitly measured target placement.

No upscaling, restoration or perceptual quality claims.
"""
import argparse
import json
import math
from pathlib import Path
from PIL import Image


def audit(path,crop,target,zoom=1):
    if (not isinstance(crop,list) or len(crop)!=4 or any(type(v) is not int for v in crop)
            or min(crop[:2])<0 or min(crop[2:])<1
            or not isinstance(target,list) or len(target)!=2
            or any(type(v) is not int or not 1<=v<=16000 for v in target)
            or type(zoom) not in (int,float) or not math.isfinite(zoom) or not 1<=zoom<=20):
        raise ValueError("Use pixel crop [x,y,w,h], positive target dimensions and peak zoom 1–20.")
    with Image.open(path) as im:
        w,h=im.size
        if im.getexif().get(274,1) in (5,6,7,8):
            w,h=h,w
    x,y,cw,ch=crop
    if x+cw>w or y+ch>h:
        raise ValueError("Crop falls outside oriented source.")
    dx,dy=target[0]*zoom/cw,target[1]*zoom/ch
    return {"source_px":[w,h],"crop_px":crop,"peak_target_px":[target[0]*zoom,target[1]*zoom],
            "enlargement_x":dx,"enlargement_y":dy,
            "status":"enlargement_review_required" if max(dx,dy)>1 else "no_enlargement_detected",
            "scope":"Sampling ratio only; not a sharpness, identity, noise or perceived quality metric."}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("image",type=Path)
    p.add_argument("--crop",nargs=4,type=int,required=True)
    p.add_argument("--target",nargs=2,type=int,required=True)
    p.add_argument("--zoom",type=float,default=1)
    a=p.parse_args()
    print(json.dumps(audit(a.image,a.crop,a.target,a.zoom),indent=2))
