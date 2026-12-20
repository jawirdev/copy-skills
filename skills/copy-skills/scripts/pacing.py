"""Measure and compare pacing from local video scene candidates or reviewed cuts.

Adapted from Open Edits study.py (shot_stats, scene detection) and REAV
compare.py (tenths, difference). See ../THIRD_PARTY_NOTICES.md for provenance.
"""
import argparse
import json
import math
from pathlib import Path
import re
import statistics
import subprocess


def detect_cuts(path, threshold):
    """FFmpeg scene-change candidates, relative to the first displayed video frame."""
    source = Path(path).resolve(strict=True)
    if not source.is_file():
        raise ValueError("Provide a local regular video file.")
    if type(threshold) not in (int, float) or not math.isfinite(threshold) or not 0 < threshold <= 1:
        raise ValueError("Threshold must be in (0, 1].")
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror",
           "-protocol_whitelist", "file", "-i", str(source), "-map", "0:V:0",
           "-vf", f"setpts=PTS-STARTPTS,select='gt(scene,{threshold})',showinfo",
           "-an", "-sn", "-dn", "-fps_mode", "passthrough", "-f", "null", "-"]
    result = subprocess.run(cmd, capture_output=True, encoding="utf-8", errors="replace", check=True, timeout=1800)
    times = []
    for line in result.stderr.splitlines():
        if "Parsed_showinfo" not in line:
            continue
        match = re.search(r"\bpts_time:([-+0-9.eE]+)", line)
        if match:
            times.append(float(match[1]))
    # Do not silently merge nearby cuts: flash/whip candidates need visual review.
    return sorted(set(t for t in times if t > 0))


def shot_stats(cuts: list[float], dur: float) -> dict:
    edges = [0.0] + cuts + [dur]
    shots = [(edges[i], edges[i + 1]) for i in range(len(edges) - 1)]
    lens = [b - a for a, b in shots]
    srt = sorted(lens)
    pct = lambda p: srt[min(len(srt) - 1, int(p * (len(srt) - 1)))] if srt else 0
    longest = sorted(range(len(shots)), key=lambda i: -lens[i])[:5]
    return {
        "shots": len(shots), "cuts_per_min": round(len(cuts) / dur * 60, 1),
        "shot_len_median": round(statistics.median(lens), 2) if lens else 0,
        "shot_len_mean": round(statistics.mean(lens), 2) if lens else 0,
        "shot_len_p10": round(pct(0.1), 2), "shot_len_p90": round(pct(0.9), 2),
        "under_1s_pct": round(100 * sum(1 for x in lens if x < 1.0) / max(1, len(lens)), 1),
        "over_3s_pct": round(100 * sum(1 for x in lens if x > 3.0) / max(1, len(lens)), 1),
        "longest_shots": [{"start": round(shots[i][0], 2), "len": round(lens[i], 2)} for i in longest],
        "_shots": shots,
    }


def tenths(p):
    bins = [0] * 10
    for c in p["cuts"]:
        bins[min(9, int(c / p["duration_s"] * 10))] += 1
    return bins


def difference(va, vb):
    if not all(
        isinstance(v, (int, float)) and not isinstance(v, bool) for v in (va, vb)
    ):
        return ""
    return f"{vb - va:+.2f}" + (f" ({(vb - va) / abs(va) * 100:+.0f}%)" if va else "")


def profile(duration_ms, cuts, basis="reviewed", threshold=None):
    if type(duration_ms) is not int or duration_ms <= 0:
        raise ValueError("Supply verified positive integer video duration in milliseconds.")
    duration = duration_ms / 1000
    if basis not in ("reviewed", "scene_candidates"):
        raise ValueError("Invalid basis.")
    if basis == "scene_candidates":
        if type(threshold) not in (int, float) or not math.isfinite(threshold) or not 0 < threshold <= 1:
            raise ValueError("Candidate profiles require a valid scene threshold.")
    elif threshold is not None:
        raise ValueError("Reviewed profiles do not use a detector threshold.")
    if not isinstance(cuts, list) or any(type(c) not in (int, float) or not math.isfinite(c)
                                         or not 0 < c < duration for c in cuts):
        raise ValueError("Cuts must be finite seconds strictly inside video duration.")
    if any(a >= b for a, b in zip(cuts, cuts[1:])):
        raise ValueError("Cuts must be strictly increasing; do not silently drop duplicates.")
    p = {"version": 1, "duration_s": duration, "cuts": cuts, "basis": basis,
         "threshold": threshold, "time_origin": "first_displayed_video_frame"}
    p["metrics"] = shot_stats(cuts, duration)
    p["cuts_by_normalized_tenth"] = tenths(p)
    p["warning"] = ("Candidate statistics are provisional; cuts, flashes and in-shot changes "
                    "need visual review." if basis == "scene_candidates" else
                    "Cut list is supplied as reviewed; this tool does not verify the review.")
    return p


def compare(a, b):
    for p in (a, b):
        if p.get("version") != 1 or p.get("time_origin") != "first_displayed_video_frame":
            raise ValueError("Expected pacing profiles v1 with matching time origin.")
        # Recompute all measurements, rather than trusting imported numbers.
    a, b = (profile(round(p["duration_s"] * 1000), p["cuts"], p["basis"], p["threshold"])
            for p in (a, b))
    if a["basis"] != b["basis"] or a["threshold"] != b["threshold"]:
        raise ValueError("Compare reviewed with reviewed, or candidates with identical thresholds.")
    keys = ("shots", "cuts_per_min", "shot_len_median", "shot_len_mean",
            "shot_len_p10", "shot_len_p90", "under_1s_pct", "over_3s_pct")
    rows = []
    for key in keys:
        va, vb = a["metrics"][key], b["metrics"][key]
        rows.append({"metric": key, "reference": va, "target": vb,
                     "delta": round(vb - va, 6), "change": difference(va, vb)})
    return {"basis": a["basis"], "threshold": a["threshold"], "metrics": rows,
            "reference_bins": a["cuts_by_normalized_tenth"],
            "target_bins": b["cuts_by_normalized_tenth"],
            "warning": "Differences are descriptive, not quality scores. Review intended adaptations."}


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    measure = sub.add_parser("profile")
    measure.add_argument("duration_ms", type=int)
    measure.add_argument("output", type=Path)
    sources = measure.add_mutually_exclusive_group(required=True)
    sources.add_argument("--video", type=Path)
    sources.add_argument("--reviewed-cuts", type=Path, help="JSON array of verified cut times in seconds")
    measure.add_argument("--threshold", type=float, default=0.30)
    diff_parser = sub.add_parser("compare")
    diff_parser.add_argument("reference", type=Path)
    diff_parser.add_argument("target", type=Path)
    diff_parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "profile":
        if args.video is not None:
            cuts = detect_cuts(args.video, args.threshold)
            data = profile(args.duration_ms, cuts, "scene_candidates", args.threshold)
        else:
            data = profile(args.duration_ms, load(args.reviewed_cuts))
    else:
        data = compare(load(args.reference), load(args.target))
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(data, out, indent=2, ensure_ascii=False, allow_nan=False)
        out.write("\n")
