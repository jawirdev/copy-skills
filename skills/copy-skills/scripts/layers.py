"""Composite animated text and image layers on a constant-rate SDR video."""
import argparse
from contextlib import contextmanager
import threading
import time
import json
import math
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from media_contract import PROBE_LIMIT, bind, checked_stream, dimensions, rate, timeline
from match_font import lettering
from graphics import bands, primitive, local_effects, validate_path


LIMITS = {"x": (-2, 3), "y": (-2, 3), "angle": (-3600, 3600),
          "height": (0, 3), "opacity": (0, 1), "blur": (0, 100),
          "glow": (0, 100), "sweep": (-2, 2), "shade": (0, 1),
          "band_y": (0, 1), "band_h": (0, 1), "shift": (-1, 1),
          "reveal": (0, 1), "path_progress": (0, 1), "shine": (-1, 2), "shine_strength": (0, 1), "shine_width": (.01, .5)}


def prepare(layer, assets, images=None):
    common = {"id", "asset", "start_ms", "end_ms", "keys", "ease", "reveal_direction", "reveal_path"}
    if "graphic" in layer:
        if "asset" in layer or "text" in layer:
            raise ValueError("Choose a generated graphic or a bound asset, not both.")
        extras = {"graphic"}
    else:
        extras = {"text", "color", "tracking_em"} if "text" in layer else {"aspect", "radius", "fit"}
    if set(layer) - common - extras:
        raise ValueError(f"Unsupported layer properties: {set(layer)-common-extras}")
    start, end = layer.get("start_ms"), layer.get("end_ms")
    if type(start) is not int or type(end) is not int or not 0 <= start < end:
        raise ValueError("Invalid layer interval.")
    if layer.get("ease", "linear") not in ("linear", "smooth", "ease_in", "ease_out", "step"):
        raise ValueError("Unknown easing.")
    keys = layer.get("keys")
    if (not isinstance(keys, list) or not keys or any(not isinstance(k, dict) for k in keys)
            or keys[0].get("ms") != 0 or "height" not in keys[0]):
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
        if type(tracking) not in (int, float) or not -.1 <= tracking <= .25:
            raise ValueError("Invalid tracking.")
        mask = lettering(path, layer["text"], tracking)
        im = Image.new("RGBA", mask.size, layer.get("color", "#ffffff"))
        im.putalpha(mask)
    else:
        path = path.resolve(strict=True)
        if images is not None and path in images:
            im = images[path]
        else:
            with Image.open(path) as source:
                im = ImageOps.exif_transpose(source).convert("RGBA")
            if images is not None:
                images[path] = im
        if type(layer.get("radius", 0)) not in (int, float) or not 0 <= layer.get("radius", 0) <= .5:
            raise ValueError("Invalid corner radius.")
    aspect = layer.get("aspect", im.width/im.height)
    if type(aspect) not in (int, float) or not 0 < aspect <= 128:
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


def _sprite(height, layer, prepared, p):
    """All local effects precede translation. Never mutate the prepared source."""
    im, aspect = prepared
    h = round(p["height"]*height)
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
        rgb = np.array(im)
        for y, x, band in bands(rgb):
            amount = np.clip((p["sweep"]-(x/w+y/h)*.5)*20+.5, 0, 1)
            band[:] = band*(1-p.get("shade", .85)*amount[:, :, None])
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
    return im


def paint(base, layer, prepared, ms):
    if layer["start_ms"] <= ms < layer["end_ms"]:
        p = pose(layer["keys"], ms-layer["start_ms"], layer.get("ease", "linear"))
        _place(base, _sprite(base.height, layer, prepared, p), p)


def _place(base, im, p):
    if im is None:
        return
    xy = (round(p.get("x", .5)*base.width-im.width/2),
          round(p.get("y", .5)*base.height-im.height/2))
    base.alpha_composite(im, dest=xy)


def composite(layers, prepared, w, h):
    """One render only. Keep at most one frame of active sprites, capped at 16 MiB."""
    cache = {}
    budget = min(w*h, 4194304)

    def draw(buf, ms):
        nonlocal budget
        base = None
        for layer, source in zip(layers, prepared):
            name = layer["id"]
            old_key, sprite = cache.get(name, (None, None))
            if not layer["start_ms"] <= ms < layer["end_ms"]:
                if sprite is not None:
                    budget += sprite.width * sprite.height
                    del cache[name]
                continue
            p = pose(layer["keys"], ms-layer["start_ms"], layer.get("ease", "linear"))
            # Each layer recipe, asset and canvas is fixed for this invocation.
            key = {k:v for k,v in p.items() if k not in ("x", "y", "ms")}
            if key != old_key:
                if sprite is not None:
                    budget += sprite.width * sprite.height
                    del cache[name]
                sprite = _sprite(h, layer, source, p)
                if sprite is None:
                    continue
                pixels = sprite.width * sprite.height
                if pixels <= budget:
                    cache[name] = key, sprite
                    budget -= pixels
            if base is None:
                base = Image.frombytes("RGB", (w,h), buf).convert("RGBA")
            _place(base, sprite, p)
        return buf if base is None else base.convert("RGB").tobytes()

    return draw


@contextmanager
def _watch_pipes(processes, seconds):
    """Interrupt blocked decoder reads or encoder writes. One timer per render."""
    done = threading.Event()
    deadline = time.monotonic() + seconds
    expired = False

    def progress():
        nonlocal deadline
        deadline = time.monotonic() + seconds

    def stop():
        for proc in processes:
            if proc.poll() is None:
                proc.kill()

    def watch():
        nonlocal expired
        while not done.wait(max(0, deadline - time.monotonic())):
            if time.monotonic() >= deadline:
                expired = True
                stop()
                return

    thread = threading.Thread(target=watch, daemon=True)
    thread.start()
    try:
        yield progress
    finally:
        done.set()
        thread.join()
        stop()
        if expired:
            raise TimeoutError("Layer pipeline stalled. Inspect resources or raise --stall-seconds.")


def video_info(path, timeout=180):
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "V:0",
        *PROBE_LIMIT, "-show_entries", "stream=nb_read_packets,width,height,avg_frame_rate,sample_aspect_ratio:stream_side_data=rotation:"
        "frame=best_effort_timestamp_time", "-of", "json", str(path)], timeout=timeout))
    stream = checked_stream(data)
    dimensions(stream["width"], stream["height"], even=True)
    fps = rate(stream["avg_frame_rate"])
    if (stream.get("sample_aspect_ratio", "1:1") not in ("1:1", "N/A")
            or any(float(d.get("rotation", 0)) % 360 for d in stream.get("side_data_list", []))):
        raise ValueError("Bake rotation and use square pixels before layering.")
    stamps = [float(f["best_effort_timestamp_time"]) for f in data["frames"]]
    timeline(fps, len(stamps))
    if any(not math.isfinite(t) or abs(t-i/float(fps)) > .0011 for i, t in enumerate(stamps)):
        raise ValueError("Use a constant-rate base starting at zero. Preserve original A/V offsets.")
    return stream["width"], stream["height"], fps, len(stamps)


def render(source, layers, assets, output, stall_seconds=180):
    if type(stall_seconds) is not int or not 1 <= stall_seconds <= 86400:
        raise ValueError("Choose a stall timeout between 1 and 86400 seconds.")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    src = source.resolve(strict=True)
    if not src.is_file() or not layers:
        raise ValueError("Supply a local base video and at least one layer.")
    if not isinstance(layers, list) or any(not isinstance(layer, dict) for layer in layers):
        raise ValueError("Supply a list of layer objects.")
    ids = [layer.get("id") for layer in layers]
    if any(not isinstance(name, str) or not name.strip() for name in ids) or len(set(ids)) != len(ids):
        raise ValueError("Assign a unique nonempty string id to each layer.")
    w, h, fps, count = video_info(src, stall_seconds)
    images = {}
    prepared = [prepare(layer, assets, images) for layer in layers]
    draw = composite(layers, prepared, w, h)
    for layer in layers:
        first = math.ceil(layer["start_ms"]*fps/1000)
        if (layer["end_ms"] > round(count*1000/fps)
                or first >= count or first*1000/fps >= layer["end_ms"]):
            raise ValueError("Layer outside base or shorter than a visible frame.")
    ff = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    local = ["-protocol_whitelist", "file", "-i", str(src)]
    decode = ff + ["-noautorotate"] + local + ["-map", "0:V:0", "-fps_mode", "passthrough",
              "-threads:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"]
    with TemporaryDirectory(dir=output.parent) as temp:
        tmp = Path(temp)/"render.mp4"
        encode = ff + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps),
              "-i", "pipe:0"] + local + ["-map", "0:v", "-map", "1:a:0?", "-map_metadata", "-1",
              "-map_chapters", "-1", "-c:a", "copy", "-c:v", "libx264", "-pix_fmt", "yuv420p",
              "-crf", "16", "-movflags", "+faststart", str(tmp)]
        with subprocess.Popen(decode, stdout=subprocess.PIPE) as dec, \
             subprocess.Popen(encode, stdin=subprocess.PIPE) as enc:
            with _watch_pipes((dec, enc), stall_seconds) as progress:
                buf = bytearray(w*h*3)
                for i in range(count):
                    if dec.stdout.readinto(buf) != len(buf):
                        raise RuntimeError("Truncated frame from decoder.")
                    enc.stdin.write(draw(buf, float(i*1000/fps)))
                    progress()
                enc.stdin.close()
                if dec.stdout.read(1) or dec.wait() or enc.wait():
                    raise RuntimeError("Decode or encode failed.")
        os.link(tmp, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("layers", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--asset", action="append", default=[], metavar="ID=PATH")
    parser.add_argument("--stall-seconds", type=int, default=180,
                        help="Time limit for probing or no frame progress, not total render time")
    args = parser.parse_args()
    render(args.base, json.loads(args.layers.read_text(encoding="utf-8-sig")),
           bind(args.asset), args.output, args.stall_seconds)
