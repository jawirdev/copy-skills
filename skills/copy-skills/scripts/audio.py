"""Local audio measurement and candidate timing cues.

Loudness and silence parsing adapted from Open Edits study.py (MIT).
See ../THIRD_PARTY_NOTICES.md. Candidates are not confirmed musical beats.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import subprocess


def number(value):
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def parse_levels(log):
    # Restrict the readings to the final ebur128 summary, not transient windows.
    summary = log.rsplit("Summary:", 1)
    if len(summary) != 2:
        raise ValueError("No final loudness summary.")
    def last(pattern):
        values = re.findall(pattern, summary[-1], re.M)
        return number(values[-1]) if values else None
    return {"integrated_lufs": last(r"^\s+I:\s+(\S+) LUFS"),
            "loudness_range_lu": last(r"^\s+LRA:\s+(\S+) LU"),
            "true_peak_dbfs": last(r"^\s+Peak:\s+(\S+) dBFS")}


def parse_silences(log):
    intervals, start = [], None
    for line in log.splitlines():
        if "silencedetect" not in line:
            continue
        match = re.search(r"silence_start:\s*([-+0-9.eE]+)", line)
        if match:
            start = float(match[1])
        match = re.search(r"silence_end:\s*([-+0-9.eE]+)", line)
        if match and start is not None:
            end = float(match[1])
            if end >= start:
                intervals.append({"start_s": start, "end_s": end, "duration_s": round(end-start, 6)})
            start = None
    return intervals, start


def measure(source):
    source = Path(source).resolve(strict=True)
    if not source.is_file():
        raise ValueError("Provide local regular media.")
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "a:0",
        "-show_entries", "stream=index,start_time,channels,sample_rate:format=start_time",
        "-of", "json", str(source)]))
    if not data.get("streams"):
        return {"audio_status": "absent", "measurements": None}
    stream = data["streams"][0]
    origin = number(data.get("format", {}).get("start_time"))
    start = number(stream.get("start_time"))
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror",
           "-protocol_whitelist", "file", "-i", str(source), "-map", f"0:{stream['index']}",
           "-vn", "-sn", "-dn", "-af",
           "asetpts=PTS-STARTPTS,ebur128=peak=true,silencedetect=noise=-38dB:d=0.35",
           "-f", "null", "-"]
    log = subprocess.run(cmd, capture_output=True, text=True, check=True).stderr
    intervals, pending = parse_silences(log)
    return {"audio_status": "measured", "stream_index": stream["index"],
            "time_origin": "first_decoded_audio_pts",
            "stream_start_relative_to_container_ms": round((start-origin)*1000, 3)
            if start is not None and origin is not None else None,
            "measurements": parse_levels(log), "silence_threshold_db": -38,
            "minimum_silence_s": 0.35, "silences": intervals,
            "unclosed_silence_start_s": pending,
            "warning": "Stream-start offset is metadata, not a verified decoded A/V anchor. "
                       "Very short or silent audio may yield the meter floor and zero range."}


def onsets(scan_dir, rise_db=8, min_gap_ms=80):
    """Find RMS rises in existing 10 ms scan windows, not spectral onsets."""
    scan_dir = Path(scan_dir)
    meta = json.loads((scan_dir / "scan.json").read_text(encoding="utf-8"))
    if meta.get("audio_index") is None:
        return {"audio_status": "absent", "candidates": []}
    if not math.isfinite(rise_db) or rise_db <= 0 or type(min_gap_ms) is not int or min_gap_ms < 10:
        raise ValueError("Use a positive finite rise and gap of at least 10 ms.")
    if meta.get("origin_us") is None:
        raise ValueError("Scan has no shared container origin; establish timing first.")
    candidates, previous, last_time = [], None, None
    with (scan_dir / "audio.csv").open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            t = number(row["time_ms"])
            if t is None or (last_time is not None and t <= last_time):
                raise ValueError("Missing or unordered audio timestamps.")
            level = number(row["rms_dbfs"])
            if level is None:
                # Silence (-inf) can start a rise; other invalid measurements break continuity.
                level = -100.0 if row["rms_dbfs"].lower() == "-inf" else None
            if (previous is not None and level is not None and last_time is not None
                    and 0 < t-last_time <= 15 and level >= -45
                    and level-previous >= rise_db
                    and (not candidates or t-candidates[-1]["time_ms"] >= min_gap_ms)):
                candidates.append({"time_ms": t, "rise_db": round(level-previous, 3)})
            previous, last_time = level, t
    return {"audio_status": "candidate_only", "time_origin": "scan_container_start",
            "rise_db": rise_db, "min_gap_ms": min_gap_ms, "candidates": candidates,
            "warning": "RMS rises are review cues, not beats, instruments or identified SFX. "
                       "Listen and inspect waveform; gradual and quiet onsets may be missed."}


def sync(beats_ms, visual_ms):
    """Compare manually reviewed audio anchors with visual anchors in a shared clock."""
    for name, values in (("audio", beats_ms), ("visual", visual_ms)):
        if (not isinstance(values, list) or not values or
                any(type(x) not in (int, float) or not math.isfinite(x) for x in values) or
                any(a >= b for a, b in zip(values, values[1:]))):
            raise ValueError(f"Provide nonempty, strictly ordered finite {name} anchors.")
    from bisect import bisect_left
    rows = []
    for visual in visual_ms:
        i = bisect_left(beats_ms, visual)
        nearest = min(beats_ms[max(0, i-1):i+1], key=lambda audio: (abs(audio-visual), audio))
        rows.append({"visual_ms": visual, "nearest_audio_ms": nearest,
                     "audio_minus_visual_ms": round(nearest-visual, 3)})
    # No BPM from unreviewed onsets. This is only an interval estimate.
    intervals = [b-a for a, b in zip(beats_ms, beats_ms[1:])]
    median = statistics.median(intervals) if intervals else None
    return {"anchor_pairs": rows, "median_audio_interval_ms": median,
            "warning": "Nearest is not necessarily the intended pairing. "
                       "Inputs must share one clock; intervals alone do not establish BPM."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("measure")
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p = sub.add_parser("onsets")
    p.add_argument("scan_dir", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--rise-db", type=float, default=8)
    p.add_argument("--min-gap-ms", type=int, default=80)
    p = sub.add_parser("sync")
    p.add_argument("anchors", type=Path, help="JSON with audio_ms and visual_ms arrays in one clock")
    p.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "measure":
        result = measure(args.source)
    elif args.command == "onsets":
        result = onsets(args.scan_dir, args.rise_db, args.min_gap_ms)
    else:
        data = json.loads(args.anchors.read_text(encoding="utf-8"))
        result = sync(data["audio_ms"], data["visual_ms"])
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2, allow_nan=False)
        out.write("\n")
