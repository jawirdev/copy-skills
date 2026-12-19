"""Composite animated text and image layers on a constant-rate SDR video."""
import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from match_font import lettering
from graphics import primitive, local_effects, validate_path


LIMITS = {"x": (-2, 3), "y": (-2, 3), "angle": (-3600, 3600),
          "height": (0, 3), "opacity": (0, 1), "blur": (0, 100),
          "glow": (0, 100), "sweep": (-2, 2), "shade": (0, 1),
          "band_y": (0, 1), "band_h": (0, 1), "shift": (-1, 1),
          "reveal": (0, 1), "path_progress": (0, 1), "shine": (-1, 2), "shine_strength": (0, 1), "shine_width": (.01, .5)}


def prepare(layer, assets):
    common = {"id", "asset", "start_ms", "end_ms", "keys", "ease", "reveal_direction", "reveal_path"}
    if "graphic" in layer:
        if "asset" in layer or "text" in layer:
            raise ValueError("Choose a generated graphic or a bound asset, not both.")
        extras = {"graphic"}
    else:
        extras = {"text", "color", "tracking_em"} if "text" in layer else {"aspect", "radius", "fit"}
    if set(layer) - common - extras:
        raise ValueError(f"Unsupported layer properties: {set(layer)-common-extras}")
    start, end = layer["start_ms"], layer["end_ms"]
    if type(start) is not int or type(end) is not int or not 0 <= start < end:
        raise ValueError("Invalid layer interval.")
    if layer.get("ease", "linear") not in ("linear", "smooth", "ease_in", "ease_out", "step"):
        raise ValueError("Unknown easing.")
    keys = layer["keys"]
    if not keys or keys[0]["ms"] != 0 or "height" not in keys[0]:
        raise ValueError("Start each layer with ms 0 and height.")
    last = -1
    for key in keys:
        if set(key) != set(keys[0]) or type(key["ms"]) is not int or not last < key["ms"] <= end-start:
            raise ValueError("Use matching keys at increasing local milliseconds.")
        last = key["ms"]
        for prop, val in key.items():
            if prop == "ms":
                continue
            if (prop not in LIMITS or type(val) not in (float, int)
                    or not LIMITS[prop][0] <= val <= LIMITS[prop][1]):
                raise ValueError(f"Invalid or unsupported key: {prop}")
    if layer.get("reveal_direction","left") not in ("left","right","top","bottom"):
        raise ValueError("Invalid reveal direction.")
    if "reveal_direction" in layer and "reveal" not in keys[0]:
        raise ValueError("Reveal direction requires a reveal key.")
    if ("reveal_path" in layer) != ("path_progress" in keys[0]):
        raise ValueError("Path reveal requires both reveal_path and path_progress.")
    if "reveal_path" in layer:
        validate_path(layer["reveal_path"])
    if "graphic" in layer:
        return primitive(layer["graphic"])
    if layer.get("fit", "cover") not in ("cover", "contain"):
        raise ValueError("Use cover or contain fit.")
    path = assets[layer["asset"]]
    if not path.is_file():
        raise FileNotFoundError(path)
    if "text" in layer:
        tracking = layer.get("tracking_em", 0)
        if not -.1 <= tracking <= .25:
            raise ValueError("Invalid tracking.")
        mask = lettering(path, layer["text"], tracking)
        im = Image.new("RGBA", mask.size, layer.get("color", "#ffffff"))
        im.putalpha(mask)
    else:
        with Image.open(path) as source:
            im = ImageOps.exif_transpose(source).convert("RGBA")
        if not 0 <= layer.get("radius", 0) <= .5:
            raise ValueError("Invalid corner radius.")
    aspect = layer.get("aspect", im.width/im.height)
    if not 0 < aspect <= 128:
        raise ValueError("Invalid aspect ratio.")
    return im, aspect


def pose(keys, ms, ease):
    for a, b in zip(keys, keys[1:]):
        if ms < b["ms"]:
            t = (ms-a["ms"])/(b["ms"]-a["ms"])
            if ease == "smooth":
                t = t*t*(3-2*t)
            elif ease == "ease_in":
                t = t*t*t
            elif ease == "ease_out":
                t = 1-(1-t)**3
            elif ease == "step":
                t = 0
            return {k: a[k]+(b[k]-a[k])*t for k in a}
    return keys[-1]


def paint(base, layer, prepared, ms):
    if not layer["start_ms"] <= ms < layer["end_ms"]:
        return
    p = pose(layer["keys"], ms-layer["start_ms"], layer.get("ease", "linear"))
    im, aspect = prepared
    h = round(p["height"]*base.height)
    w = round(h*aspect)
    if min(w, h) < 1 or p.get("opacity", 1) == 0:
        return
    if max(w, h) > 12000 or w*h > 24000000:
        raise ValueError("Layer exceeds render limits. Check aspect and height.")
    if layer.get("fit") == "contain":
        fitted = ImageOps.contain(im, (w,h), method=Image.Resampling.LANCZOS)
        im = Image.new("RGBA", (w,h))
        im.alpha_composite(fitted, dest=((w-fitted.width)//2, (h-fitted.height)//2))
    else:
        im = ImageOps.fit(im, (w, h), method=Image.Resampling.LANCZOS)
    if layer.get("radius"):
        shape = Image.new("L", im.size)
        ImageDraw.Draw(shape).rounded_rectangle((0, 0, w-1, h-1),
            radius=round(layer["radius"]*min(w, h)), fill=255)
        im.putalpha(Image.composite(im.getchannel("A"), Image.new("L", im.size), shape))
    if "sweep" in p:
        # A softened diagonal shadow in layer space. Never darken adjacent layers.
        y, x = np.ogrid[:h, :w]
        amount = np.clip((p["sweep"]-(x/w+y/h)*.5)*20+.5, 0, 1)
        rgb = np.array(im)
        rgb[:, :, :3] = rgb[:, :, :3]*(1-p.get("shade", .85)*amount[:, :, None])
        im = Image.fromarray(rgb)
    im = local_effects(im, p, layer.get("reveal_direction","left"), layer.get("reveal_path"))
    if p.get("angle"):
        im = im.rotate(-p["angle"], Image.Resampling.BICUBIC, expand=True)
    dx = round(p.get("shift", 0)*im.width)
    if dx:
        # Pad before shifting so a torn edge can extend beyond the silhouette.
        a = round(p.get("band_y", .5)*im.height)
        b = min(im.height, a+round(p.get("band_h", .1)*im.height))
        if b > a:
            strip = im.crop((0, a, im.width, b))
            im.paste((0, 0, 0, 0), (0, a, im.width, b))
            im = ImageOps.expand(im, (abs(dx), 0), fill=(0, 0, 0, 0))
            im.paste(strip, (abs(dx)+dx, a))
    blur, glow = p.get("blur", 0), p.get("glow", 0)
    if blur or glow:
        im = ImageOps.expand(im, math.ceil(3*(blur+glow)), fill=(0, 0, 0, 0))
        if blur:
            im = im.convert("RGBa").filter(ImageFilter.GaussianBlur(blur)).convert("RGBA")
        if glow:
            under = im.convert("RGBa").filter(ImageFilter.GaussianBlur(glow)).convert("RGBA")
            im = Image.alpha_composite(under, im)
    if "opacity" in p:
        im.putalpha(im.getchannel("A").point(lambda value: value*p["opacity"]))
    xy = (round(p.get("x", .5)*base.width-im.width/2),
          round(p.get("y", .5)*base.height-im.height/2))
    base.alpha_composite(im, dest=xy)


def video_info(path):
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "V:0",
        "-show_entries", "stream=width,height,avg_frame_rate,sample_aspect_ratio:"
        "frame=best_effort_timestamp_time", "-of", "json", str(path)]))
    stream = data["streams"][0]
    fps = Fraction(stream["avg_frame_rate"])
    if fps <= 0 or stream.get("sample_aspect_ratio", "1:1") not in ("1:1", "N/A"):
        raise ValueError("Use a square-pixel constant-rate base.")
    stamps = [float(f["best_effort_timestamp_time"]) for f in data["frames"]]
    if not stamps or any(abs(t-i/float(fps)) > .0011 for i, t in enumerate(stamps)):
        raise ValueError("Use a constant-rate base starting at zero. Preserve original A/V offsets.")
    if stream["width"] % 2 or stream["height"] % 2:
        raise ValueError("Use even dimensions.")
    return stream["width"], stream["height"], fps, len(stamps)


def render(source, layers, assets, output):
    if output.exists():
        raise FileExistsError(output)
    src = source.resolve(strict=True)
    if not src.is_file() or not layers:
        raise ValueError("Supply a local base video and at least one layer.")
    ids = [layer["id"] for layer in layers]
    if len(set(ids)) != len(ids) or any(not isinstance(name, str) or not name for name in ids):
        raise ValueError("Assign a unique nonempty string id to each layer.")
    w, h, fps, count = video_info(src)
    prepared = [prepare(layer, assets) for layer in layers]
    for layer in layers:
        first = math.ceil(layer["start_ms"]*fps/1000)
        if (layer["end_ms"] > round(count*1000/fps)
                or first >= count or first*1000/fps >= layer["end_ms"]):
            raise ValueError("Layer outside base or shorter than a visible frame.")
    ff = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    local = ["-protocol_whitelist", "file", "-i", str(src)]
    decode = ff + ["-noautorotate"] + local + ["-map", "0:V:0", "-fps_mode", "passthrough",
              "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"]
    with TemporaryDirectory(dir=output.parent) as temp:
        tmp = Path(temp)/"render.mp4"
        encode = ff + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps),
              "-i", "pipe:0"] + local + ["-map", "0:v", "-map", "1:a:0?", "-map_metadata", "-1",
              "-map_chapters", "-1", "-c:a", "copy", "-c:v", "libx264", "-pix_fmt", "yuv420p",
              "-crf", "16", "-movflags", "+faststart", str(tmp)]
        with subprocess.Popen(decode, stdout=subprocess.PIPE) as dec, \
             subprocess.Popen(encode, stdin=subprocess.PIPE) as enc:
            try:
                for i in range(count):
                    buf = dec.stdout.read(w*h*3)
                    base = Image.frombytes("RGB", (w, h), buf).convert("RGBA")
                    for layer, baked in zip(layers, prepared):
                        paint(base, layer, baked, float(i*1000/fps))
                    enc.stdin.write(base.convert("RGB").tobytes())
                enc.stdin.close()
                if dec.stdout.read(1) or dec.wait() or enc.wait():
                    raise RuntimeError("Decode or encode failed.")
            finally:
                for proc in (dec, enc):
                    if proc.poll() is None:
                        proc.kill()
        os.link(tmp, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("layers", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--asset", action="append", default=[], metavar="ID=PATH")
    args = parser.parse_args()
    bindings = dict(pair.split("=", 1) for pair in args.asset)
    render(args.base, json.loads(args.layers.read_text(encoding="utf-8")),
           {k: Path(v) for k, v in bindings.items()}, args.output)
