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
        # An interior border from morphological erosion; transparent outside shape.
        from PIL import ImageFilter
        inner = mask.filter(ImageFilter.MinFilter(2*width+1))
        edge = ImageChops.subtract(mask, inner)
        # MinFilter treats the image boundary as extended; explicitly handle a full rect.
        if kind == "rect" and not radius:
            edge = Image.new("L", (w,h), 255)
            ImageDraw.Draw(edge).rectangle((width,width,w-1-width,h-1-width), fill=0)
        else:
            # Include visible portions of the contour touching image edges.
            d = ImageDraw.Draw(edge)
            for rect in ((0,0,w-1,width-1),(0,h-width,w-1,h-1),
                         (0,0,width-1,h-1),(w-width,0,w-1,h-1)):
                d.rectangle(rect, fill=255)
            edge = ImageChops.multiply(edge, mask)
        stroke = Image.new("RGBA", (w,h), color(spec["stroke"]))
        stroke.putalpha(ImageChops.multiply(stroke.getchannel("A"), edge))
        im = Image.alpha_composite(im, stroke)
    return im, aspect


def local_effects(im, pose):
    """Apply reveal and specular-like highlight in local layer coordinates."""
    w, h = im.size
    if "shine" in pose and pose.get("shine_strength", .35):
        y, x = np.ogrid[:h, :w]
        # White diagonal band; keep original alpha and leave neighbors untouched.
        distance = ((x+.5)/w + (y+.5)/h)*.5 - pose["shine"]
        strength = np.exp(-.5*(distance/pose.get("shine_width", .08))**2)*pose.get("shine_strength", .35)
        data = np.asarray(im).copy()
        data[:, :, :3] = np.rint(data[:, :, :3]+(255-data[:, :, :3])*strength[:, :, None]).astype(np.uint8)
        im = Image.fromarray(data)
    if "reveal" in pose:
        amount = pose["reveal"]
        mask = Image.new("L", (w,h))
        if amount > 0:
            end = min(w, round(w*amount))
            if end:
                ImageDraw.Draw(mask).rectangle((0,0,end-1,h-1), fill=255)
        im.putalpha(ImageChops.multiply(im.getchannel("A"), mask))
    return im
