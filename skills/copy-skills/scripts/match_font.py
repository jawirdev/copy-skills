"""Rank local fonts against a single line of known text. Lower distance is better."""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from measure import frame, inputs, isolate


def lettering(path, text, tracking):
    """Render at a common em size. Extra tracking is for simple Latin runs."""
    if not path.is_file():
        raise FileNotFoundError(path)
    if not text.strip() or len(text) > 128 or '\n' in text:
        raise ValueError("Supply one short line of visible text.")
    font = ImageFont.truetype(str(path.resolve()), 128)
    if tracking:
        if not text.isascii():
            raise ValueError("Use zero tracking for shaped or non-ASCII text.")
        runs = [(font.getlength(text[:i+1]) - font.getlength(c) + i*tracking*128, c)
                for i, c in enumerate(text)]
    else:
        runs = [(0, text)]
    bounds = [(x+l, t, x+r, b) for x, run in runs
              for l, t, r, b in [font.getbbox(run, anchor="ls")]]
    left, top = min(b[0] for b in bounds), min(b[1] for b in bounds)
    right, bottom = max(b[2] for b in bounds), max(b[3] for b in bounds)
    im = Image.new("L", (round(right-left)+8, bottom-top+8))
    draw = ImageDraw.Draw(im)
    for x, run in runs:
        draw.text((x-left+4, 4-top), run, font=font, fill=255, anchor="ls")
    if not im.getbbox():
        raise ValueError("No glyphs rendered.")
    return im.crop(im.getbbox())


def rank(target, text, paths):
    ref = np.asarray(target, dtype=float)/255
    trials = []
    spacing = [-.04, -.02, 0, .02, .04] if text.isascii() and len(text) > 1 else [0]
    for path in paths:
        options = []
        for tracking in spacing:
            sample = lettering(path, text, tracking)
            width = max(1, round(sample.width*target.height/sample.height))
            fitted = sample.resize((width, target.height), Image.Resampling.LANCZOS)
            # Compare at equal ink height on a common centered canvas, never stretch X.
            n = max(width, target.width)

            def center(data):
                gap = n-data.shape[1]
                return np.pad(data, ((0, 0), (gap//2, gap-gap//2)))

            a, b = center(ref), center(np.asarray(fitted, dtype=float)/255)
            distance = np.abs(a-b).sum()/np.maximum(a, b).sum()
            options.append(({"font": str(path), "tracking_em": tracking,
                             "width_error_px": width-target.width,
                             "distance": round(float(distance), 6)}, fitted))
        trials.append(min(options, key=lambda pair: pair[0]["distance"]))
    return sorted(trials, key=lambda pair: pair[0]["distance"])


def specimen(target, trials):
    rows = [target] + [mask for _, mask in trials[:3]]
    width, step = max(im.width for im in rows)+12, target.height+10
    out = Image.new("L", (width, step*len(rows)))
    for i, im in enumerate(rows):
        out.paste(im, ((width-im.width)//2, i*step+5))
    return out


if __name__ == "__main__":
    parser = inputs(__doc__)
    parser.add_argument("--text", required=True)
    parser.add_argument("--fonts", type=Path, nargs="+", required=True)
    parser.add_argument("--deskew", type=float, default=0, help="Counterclockwise degrees")
    parser.add_argument("--sheet", type=Path)
    args = parser.parse_args()
    source = frame(args.source, args.frame)
    info, sample = isolate(source, args.box, args.threshold,
                           args.light, args.deskew)
    trials = rank(sample, args.text, args.fonts)
    # A ranking that changes with modest contrast shifts needs more evidence.
    winners = {}
    for threshold in (args.threshold-20, args.threshold, args.threshold+20):
        try:
            _, ink = isolate(source, args.box, threshold, args.light, args.deskew)
        except ValueError:
            winners[threshold] = None
            continue
        rows = trials if threshold == args.threshold else rank(ink, args.text, args.fonts)
        winners[threshold] = rows[0][0]["font"]
    info["leaders_by_threshold"] = winners
    info["unstable"] = len(set(winners.values())) > 1
    if args.sheet:
        with args.sheet.open("xb") as file:
            specimen(sample, trials).save(file, "PNG")
    print(json.dumps(dict(info, deskewed_ink_px=sample.size,
                          candidates=[entry for entry, _ in trials]), indent=2))
