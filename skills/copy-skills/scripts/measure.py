"""Measure an isolated, contrasting element on a displayed frame."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image


def frame(path, index):
    if not path.is_file() or index < 0:
        raise ValueError("Choose a local file and a nonnegative frame index.")
    data = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-protocol_whitelist", "file",
        "-i", str(path.resolve()), "-map", "0:V:0", "-vf", f"select=eq(n\\,{index})",
        "-frames:v", "1", "-c:v", "png", "-f", "image2pipe", "pipe:1"], timeout=180)
    if not data:
        raise ValueError("Frame outside the decoded video.")
    return Image.open(BytesIO(data)).convert("L")


def frames(path, indices):
    """Decode a small selection once in presentation order, without CFR duplication."""
    wanted = sorted(set(indices))
    if (not path.is_file() or not 1 <= len(wanted) <= 6 or
            any(type(i) is not int or not 0 <= i <= 100000 for i in wanted)):
        raise ValueError("Expected 1–6 local decoded frame indices.")
    if len(wanted) == 1:
        return {wanted[0]: frame(path, wanted[0])}
    expr = "+".join(f"eq(n\\,{i})" for i in wanted)
    # Keep FFmpeg's native PNG conversion, including high-depth input behavior.
    with TemporaryDirectory() as work:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n",
                        "-protocol_whitelist", "file", "-i", str(path.resolve()),
                        "-map", "0:V:0", "-vf", "select="+expr, "-fps_mode", "passthrough",
                        "-frames:v", str(len(wanted)), "-threads:v", "1", "-c:v", "png",
                        "-start_number", "0", "%d.png"], cwd=work, check=True, timeout=180)
        result = {}
        for pos, index in enumerate(wanted):
            png = Path(work)/f"{pos}.png"
            if not png.is_file():
                raise ValueError("Frame outside the decoded video.")
            with Image.open(png) as im:
                result[index] = im.convert("L")
        return result


def isolate(image, box, threshold, light=False, deskew=0):
    x, y, w, h = box
    if min(x, y) < 0 or min(w, h) < 1 or x+w > image.width or y+h > image.height:
        raise ValueError("Region falls outside the frame.")
    if not 0 < threshold < 256:
        raise ValueError("Threshold must be in 1..255.")
    region = image.crop((x, y, x+w, y+h))

    def mask(im):
        return im.point(lambda p: 255 if (p >= threshold) == light else 0)

    binary = mask(region)
    bounds = binary.getbbox()
    if bounds is None or binary.getextrema()[0] == 255:
        raise ValueError("No isolated foreground. Check polarity, crop and threshold.")
    left, top, right, bottom = bounds
    geometry = {
        "box_xywh": [x+left, y+top, right-left, bottom-top],
        "center_x": (x+(left+right)/2)/image.width,
        "center_y": (y+(top+bottom)/2)/image.height,
        "width": (right-left)/image.width, "height": (bottom-top)/image.height,
        "touches_crop": left == 0 or top == 0 or right == w or bottom == h
    }
    if deskew:
        binary = mask(region.rotate(deskew, Image.Resampling.BICUBIC, expand=True,
                                    fillcolor=0 if light else 255))
    if not binary.getbbox():
        raise ValueError("No foreground survived deskew.")
    return geometry, binary.crop(binary.getbbox())


def inputs(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("source", type=Path)
    parser.add_argument("--frame", type=int, default=0)
    parser.add_argument("--box", nargs=4, type=int, required=True, metavar=("X", "Y", "W", "H"))
    parser.add_argument("--threshold", type=int, default=128)
    parser.add_argument("--light", action="store_true", help="Light foreground on dark")
    return parser


if __name__ == "__main__":
    args = inputs(__doc__).parse_args()
    try:
        info, _ = isolate(frame(args.source, args.frame), args.box, args.threshold, args.light)
    except ValueError as error:
        raise SystemExit(str(error)) from None
    print(json.dumps(info, indent=2))
