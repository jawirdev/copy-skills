"""Render one still or video per S-prefixed shot. Outputs a silent timing preview."""
import argparse
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from media_contract import MAX_MS, dimensions, rate, timeline


def frame_rate(value):
    # argparse supplies integer rates as strings. JSON contracts use integers.
    if isinstance(value, str) and "/" not in value:
        value = int(value)
    return rate(value)


def render(plan, clips, output, width, height, fps):
    fps = frame_rate(fps)
    dimensions(width, height, even=True)
    if not isinstance(plan, dict) or not isinstance(plan.get("events"), list):
        raise ValueError("Provide an event list.")
    target = plan.get("target_ms")
    if type(target) is not int or not 1 <= target <= MAX_MS:
        raise ValueError("Provide a target of 1–600000 integer milliseconds.")
    expected = round(target * fps / 1000)
    timeline(fps, expected)
    shots, seen = [], set()
    for event in plan["events"]:
        name = event.get("id") if isinstance(event, dict) else None
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("Use unique, nonempty event IDs.")
        seen.add(name)
        if name.startswith("S"):
            shots.append(event)
    if not shots or len(shots) != len(clips):
        raise ValueError("Provide one file per S shot, in timeline order.")
    output = Path(output).absolute()
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    cmd = ["ffmpeg", "-nostdin", "-n", "-v", "error", "-xerror"]
    filters, labels = [], []
    previous = 0
    for i, (shot, clip) in enumerate(zip(shots, clips)):
        start, end = shot.get("start_ms"), shot.get("end_ms")
        if type(start) is not int or type(end) is not int or start != previous or not start < end <= target:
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
    if previous != target:
        raise ValueError("Shots must cover the target exactly.")
    # A one-frame segment has no second timestamp for concat to infer its duration.
    # Place all selected frames on one output clock, including consecutive flashes.
    filters.append("".join(labels) + f"concat=n={len(shots)}:v=1:a=0,"
                   f"settb=expr={fps.denominator}/{fps.numerator},setpts=N[v]")
    cmd.extend(["-filter_complex", ";".join(filters), "-map", "[v]", "-an",
                "-map_metadata", "-1", "-c:v", "libx264", "-crf", "18", "-r", str(fps),
                "-movflags", "+faststart", "-f", "mp4", "-progress", "pipe:1", "-nostats"])
    with TemporaryDirectory(dir=output.parent) as work:
        stage = Path(work) / "preview.mp4"
        progress = subprocess.check_output(cmd + [str(stage)], timeout=1800)
        final = dict(line.split(b"=", 1) for line in progress.splitlines() if b"=" in line)
        if (final.get(b"progress") != b"end" or int(final.get(b"frame", -1)) != expected
                or stage.is_symlink() or not stage.is_file() or not stage.stat().st_size):
            raise RuntimeError("Incomplete preview. Check the encoder and planned frame count.")
        os.link(stage, output)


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
