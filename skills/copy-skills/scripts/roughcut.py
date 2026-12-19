"""Render one still or video per S-prefixed shot. Outputs a silent timing preview."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess


def frame_rate(value):
    if isinstance(value, str) and "/" in value:
        from render_audit import rate
        return rate(value)
    if isinstance(value, str):
        value = int(value)
    if type(value) is not int or value <= 0:
        raise ValueError("Use a positive integer FPS or a ratio such as 30000/1001.")
    return Fraction(value)


def render(plan, clips, output, width, height, fps):
    fps = frame_rate(fps)
    shots = [e for e in plan["events"] if e["id"].startswith("S")]
    if not shots or len(shots) != len(clips):
        raise ValueError("Provide one file per S shot, in timeline order.")
    if width <= 0 or height <= 0 or width % 2 or height % 2:
        raise ValueError("Use positive even dimensions.")
    if output.exists():
        raise FileExistsError(output)
    cmd = ["ffmpeg", "-nostdin", "-n", "-v", "error", "-xerror"]
    filters, labels = [], []
    previous = 0
    for i, (shot, clip) in enumerate(zip(shots, clips)):
        start, end = shot["start_ms"], shot["end_ms"]
        if type(start) is not int or type(end) is not int or start != previous:
            raise ValueError("Shots must be contiguous from 0, with no overlaps.")
        frames = round(end * fps / 1000) - round(start * fps / 1000)
        if frames < 1:
            raise ValueError(f"Shot {shot['id']} is shorter than one target frame.")
        previous = end
        source = clip.resolve(strict=True)
        if not source.is_file():
            raise ValueError("Provide local media files.")
        cmd.extend(["-protocol_whitelist", "file", "-i", str(source)])
        filters.append(
            f"[{i}:V:0]setpts=PTS-STARTPTS,"
            f"fps={fps}:eof_action=pass,tpad=stop_mode=clone:stop={frames},"
            f"trim=end_frame={frames},"
            f"scale={width}:{height}:force_original_aspect_ratio=decrease:"
            f"force_divisible_by=2,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,"
            f"setsar=1,format=yuv420p[v{i}]")
        labels.append(f"[v{i}]")
    if previous != plan["target_ms"]:
        raise ValueError("Shots must cover the target exactly.")
    # A one-frame segment has no second timestamp for concat to infer its duration.
    # Place all selected frames on one output clock, including consecutive flashes.
    filters.append("".join(labels) + f"concat=n={len(shots)}:v=1:a=0,"
                   f"settb=expr={fps.denominator}/{fps.numerator},setpts=N[v]")
    cmd.extend(["-filter_complex", ";".join(filters), "-map", "[v]", "-an",
                "-map_metadata", "-1", "-c:v", "libx264", "-crf", "18", "-r", str(fps),
                "-movflags", "+faststart", "-f", "mp4", str(output.absolute())])
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("clips", nargs="+", type=Path)
    parser.add_argument("--width", default=720, type=int)
    parser.add_argument("--height", default=1280, type=int)
    parser.add_argument("--fps", default="30", help="positive integer or ratio such as 30000/1001")
    args = parser.parse_args()
    render(json.loads(args.plan.read_text(encoding="utf-8-sig")), args.clips,
           args.output, args.width, args.height, args.fps)
