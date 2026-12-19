"""Build transparent, editable 2D graphic primitives from declarative data.

No external assets, image generation, SVG execution or network access.
"""
import math
import re

import numpy as np
from PIL import Image, ImageDraw, ImageChops

SIZE = 1024


def numeric(value, lo, hi):
    if type(value) not in (int, float) or not math.isfinite(value) or not lo <= value <= hi:
        raise ValueError(f"Expected a finite number in [{lo}, {hi}].")
    return value


def color(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?", value):
        raise ValueError("Use #RRGGBB or #RRGGBBAA colors.")
    return tuple(bytes.fromhex(value[1:])) + ((255,) if len(value) == 7 else ())


def erode_binary(mask, radius):
    """Square interior erosion with a zero exterior, linear work in pixels."""
    a = (np.asarray(mask) == 255).astype(np.int32)
    k = 2*radius+1
    # Two separable sliding sums, not an expensive k*k rank filter.
    for axis in (1, 0):
        pad = [(0,0),(0,0)]
        pad[axis] = (radius,radius)
        p = np.pad(a,pad)
        pad[axis] = (1,0)
        s = np.cumsum(np.pad(p,pad),axis=axis,dtype=np.int32)
        a = (np.diff(s,n=1,axis=axis) if k==1 else
             (s[:,k:]-s[:,:-k] if axis==1 else s[k:,:]-s[:-k,:]))
        a = (a==k).astype(np.int32)
    return Image.fromarray((a*255).astype(np.uint8))


def validate_path(spec):
    if not isinstance(spec,dict) or set(spec)!={"strokes","width"}:
        raise ValueError("Path reveal needs strokes and width.")
    numeric(spec["width"],.002,1)
    strokes=spec["strokes"]
    if not isinstance(strokes,list) or not 1<=len(strokes)<=32:
        raise ValueError("Use 1–32 ordered strokes.")
    total=0
    for points in strokes:
        if not isinstance(points,list) or not 2<=len(points)<=128:
            raise ValueError("Use 2–128 normalized points per stroke.")
        total+=len(points)
        for p in points:
            if not isinstance(p,list) or len(p)!=2:
                raise ValueError("Path points must be normalized [x,y].")
            for v in p:
                numeric(v,0,1)
        if all(p==points[0] for p in points):
            raise ValueError("Each stroke must have nonzero length.")
    if total>512:
        raise ValueError("Use at most 512 points per path.")
    return spec


def path_mask(size,spec,progress):
    """Cumulative brush reveal, arc length measured in actual layer pixels."""
    validate_path(spec)
    numeric(progress,0,1)
    w,h=size
    mask=Image.new("L",size)
    if progress==0:
        return mask
    strokes=[[(p[0]*(w-1),p[1]*(h-1)) for p in stroke] for stroke in spec["strokes"]]
    lengths=[[math.dist(a,b) for a,b in zip(stroke,stroke[1:])] for stroke in strokes]
    remaining=sum(sum(row) for row in lengths)*progress
    width=max(1,round(spec["width"]*min(w,h)))
    radius=(width-1)/2
    d=ImageDraw.Draw(mask)
    for stroke,segs in zip(strokes,lengths):
        if remaining<=0:
            break
        for a,b,length in zip(stroke,stroke[1:],segs):
            if remaining<=0:
                break
            if not length:
                continue
            f=min(1,remaining/length)
            end=(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f)
            d.line([a,end],fill=255,width=width)
            for x,y in (a,end):
                d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=255)
            remaining-=length*f
    return mask


def primitive(spec):
    if not isinstance(spec, dict) or set(spec) - {
            "kind", "aspect", "fill", "gradient", "radius", "stroke", "stroke_width", "points"}:
        raise ValueError("Unknown graphic properties.")
    kind = spec.get("kind")
    if kind not in ("rect", "ellipse", "polygon"):
        raise ValueError("Supported graphics: rect, ellipse, polygon.")
    aspect = numeric(spec.get("aspect", 1), .0625, 16)
    w, h = (SIZE, round(SIZE/aspect)) if aspect >= 1 else (round(SIZE*aspect), SIZE)
    radius = numeric(spec.get("radius", 0), 0, .5)
    if "radius" in spec and kind != "rect":
        raise ValueError("Radius only applies to rect.")
    if "points" in spec and kind != "polygon":
        raise ValueError("Points only apply to polygon.")
    pts = None
    if kind == "polygon":
        points = spec.get("points")
        if not isinstance(points, list) or not 3 <= len(points) <= 64:
            raise ValueError("Use 3–64 normalized polygon points.")
        pts = []
        for p in points:
            if not isinstance(p, list) or len(p) != 2:
                raise ValueError("Use normalized [x,y] coordinates.")
            pts.append((round(numeric(p[0], 0, 1)*(w-1)), round(numeric(p[1], 0, 1)*(h-1))))
        if len(set(pts)) < 3:
            raise ValueError("Polygon needs at least three distinct raster points.")
    if ("fill" in spec) == ("gradient" in spec):
        raise ValueError("Provide exactly one fill or gradient.")
    if "gradient" in spec:
        g = spec["gradient"]
        if not isinstance(g, dict) or set(g) != {"from", "to", "axis"} or g["axis"] not in ("x", "y"):
            raise ValueError("Gradient needs from, to and axis x or y.")
        a, b = np.array(color(g["from"]), dtype=np.float32), np.array(color(g["to"]), dtype=np.float32)
        n = w if g["axis"] == "x" else h
        data = np.rint(a + (b-a)*np.linspace(0, 1, n, dtype=np.float32)[:, None]).astype(np.uint8)
        data = np.broadcast_to(data[None, :, :] if g["axis"] == "x" else data[:, None, :], (h,w,4))
        im = Image.fromarray(np.ascontiguousarray(data))
    else:
        im = Image.new("RGBA", (w, h), color(spec["fill"]))

    def draw_shape(target, fill):
        d = ImageDraw.Draw(target)
        if kind == "rect":
            d.rounded_rectangle((0,0,w-1,h-1), radius=round(radius*min(w,h)), fill=fill)
        elif kind == "ellipse":
            d.ellipse((0,0,w-1,h-1), fill=fill)
        else:
            d.polygon(pts, fill=fill)

    mask = Image.new("L", (w,h))
    draw_shape(mask, 255)
    if mask.getbbox() is None:
        raise ValueError("Empty graphic.")
    im.putalpha(ImageChops.multiply(im.getchannel("A"), mask))
    if "stroke" in spec or "stroke_width" in spec:
        if "stroke" not in spec or "stroke_width" not in spec:
            raise ValueError("Stroke needs both color and width.")
        width = max(1, round(numeric(spec["stroke_width"], .001, .1)*min(w,h)))
        # Explicit zero exterior avoids missing edges; separable sums bound work.
        edge = ImageChops.subtract(mask, erode_binary(mask, width))
        stroke = Image.new("RGBA", (w,h), color(spec["stroke"]))
        stroke.putalpha(ImageChops.multiply(stroke.getchannel("A"), edge))
        im = Image.alpha_composite(im, stroke)
    return im, aspect


def bands(data):
    """Bound floating-point work arrays without changing global pixel coordinates."""
    h, w = data.shape[:2]
    rows = max(1, 65536 // w)
    for lo in range(0, h, rows):
        hi = min(h, lo+rows)
        y, x = np.ogrid[lo:hi, :w]
        yield y, x, data[lo:hi, :, :3]


def local_effects(im, pose, reveal_direction="left", reveal_path=None):
    """Apply reveal and specular-like highlight in local layer coordinates."""
    w, h = im.size
    if "shine" in pose and pose.get("shine_strength", .35):
        data = np.array(im)
        for y, x, band in bands(data):
            distance = ((x+.5)/w + (y+.5)/h)*.5 - pose["shine"]
            strength = np.exp(-.5*(distance/pose.get("shine_width", .08))**2)*pose.get("shine_strength", .35)
            band[:] = np.rint(band+(255-band)*strength[:, :, None]).astype(np.uint8)
        im = Image.fromarray(data)
    if "reveal" in pose:
        amount = pose["reveal"]
        mask = Image.new("L", (w,h))
        if amount > 0:
            horizontal=reveal_direction in ("left","right")
            extent=w if horizontal else h
            end=min(extent,round(extent*amount))
            if end:
                boxes={"left":(0,0,end-1,h-1),"right":(w-end,0,w-1,h-1),
                       "top":(0,0,w-1,end-1),"bottom":(0,h-end,w-1,h-1)}
                ImageDraw.Draw(mask).rectangle(boxes[reveal_direction],fill=255)
        im.putalpha(ImageChops.multiply(im.getchannel("A"), mask))
    if reveal_path is not None:
        mask=path_mask(im.size,reveal_path,pose["path_progress"])
        im.putalpha(ImageChops.multiply(im.getchannel("A"),mask))
    return im
