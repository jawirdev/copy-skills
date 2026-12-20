"""Mix explicit local audio cues onto a finished, zero-start MP4 and verify it.

Requires FFmpeg/ffprobe. No automatic asset selection or network downloads.
"""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from audio import parse_levels
from media_contract import MAX_MS, bind, revision

RATE = 48000
MAX_CUES = 32
FF = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]


def local(path):
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("Provide a regular local media file.")
    return path


def input_args(path):
    return ["-protocol_whitelist", "file", "-i", str(path)]


def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", *input_args(local(path)), "-show_streams",
        "-of", "json"], timeout=180))["streams"]


def streams(path):
    data = probe(path)
    return ([s for s in data if s["codec_type"] == "video"
             and not s.get("disposition", {}).get("attached_pic")],
            [s for s in data if s["codec_type"] == "audio"])


def duration_ms(stream):
    try:
        value = float(stream["duration"]) * 1000
    except (KeyError, TypeError, ValueError):
        raise ValueError("Stream duration unavailable; conform in an editor first.") from None
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Invalid stream duration.")
    return round(value)


def validate_ducking(spec, ids):
    if not isinstance(spec, dict) or set(spec) != {
            "key_ids", "bed_ids", "threshold_db", "ratio", "attack_ms", "release_ms"}:
        raise ValueError("Provide explicit sidechain groups and compressor settings.")
    used = set()
    for group in ("key_ids", "bed_ids"):
        names = spec[group]
        if not isinstance(names, list) or not names or len(names) > len(ids):
            raise ValueError("Use nonempty lists of cue IDs for ducking.")
        for name in names:
            if not isinstance(name, str) or name not in ids or name in used:
                raise ValueError("Ducking needs unique, known, disjoint key and bed IDs.")
            used.add(name)
    for field, low, high in (("threshold_db", -60, 0), ("ratio", 1, 20),
                             ("attack_ms", .01, 2000), ("release_ms", .01, 9000)):
        value = spec[field]
        if type(value) not in (int, float) or not low <= value <= high:
            raise ValueError(f"Invalid ducking {field}.")


def duck(graph, spec, labels, samples):
    # Only generated labels and validated numbers enter the filter expression.
    # Feed equal blocks on both inputs, preserving the final partial block.
    for group in ("key", "bed"):
        inputs = [labels.pop(name) for name in spec[group + "_ids"]]
        graph.append("".join(inputs) +
                     f"amix=inputs={len(inputs)}:normalize=0:duration=longest,"
                     f"apad=whole_len={samples},atrim=end_sample={samples},"
                     f"asetnsamples=n=1024:p=0[{group}]")
    graph.append("[key]asplit=2[direct][control]")
    threshold = 10 ** (spec["threshold_db"] / 20)
    graph.append(f"[bed][control]sidechaincompress=threshold={threshold:.12f}:"
                 f"ratio={spec['ratio']}:attack={spec['attack_ms']}:"
                 f"release={spec['release_ms']}:detection=rms:makeup=1[ducked]")
    return ["[ducked]", "[direct]", *labels.values()]


def validate(plan):
    if not isinstance(plan, dict) or set(plan) - {"version", "duration_ms", "replace_base_audio", "cues", "ducking"}:
        raise ValueError("Unknown or invalid mix plan fields.")
    if type(plan.get("version")) is not int or plan["version"] != 1:
        raise ValueError("Expected mix plan v1.")
    total = plan.get("duration_ms")
    if type(total) is not int or not 1 <= total <= MAX_MS:
        raise ValueError("Use a positive duration up to 600000 ms; longer edits need a full editor.")
    if type(plan.get("replace_base_audio", False)) is not bool:
        raise ValueError("replace_base_audio must be boolean.")
    cues = plan.get("cues")
    if not isinstance(cues, list) or not 1 <= len(cues) <= MAX_CUES:
        raise ValueError("Supply 1–32 explicit audio cues.")
    result, seen = [], set()
    for c in cues:
        if not isinstance(c, dict) or set(c) - {"id", "asset", "start_ms", "source_in_ms",
                "duration_ms", "gain_db", "fade_in_ms", "fade_out_ms"}:
            raise ValueError("Unknown or invalid cue fields.")
        name, asset = c.get("id"), c.get("asset")
        if not isinstance(name, str) or not name or name in seen or not isinstance(asset, str) or not asset:
            raise ValueError("Use unique cue IDs and explicit asset IDs.")
        seen.add(name)
        start, length = c.get("start_ms"), c.get("duration_ms")
        offset = c.get("source_in_ms", 0)
        fi, fo = c.get("fade_in_ms", 0), c.get("fade_out_ms", 0)
        if (any(type(v) is not int for v in (start, length, offset, fi, fo))
                or min(start, offset, fi, fo) < 0 or length <= 0
                or start + length > total or fi + fo > length):
            raise ValueError(f"Invalid cue interval or fades: {name}")
        gain = c.get("gain_db", 0)
        if type(gain) not in (int, float) or not math.isfinite(gain) or not -60 <= gain <= 12:
            raise ValueError(f"Gain must be between -60 and +12 dB: {name}")
        result.append(dict(c, source_in_ms=offset, fade_in_ms=fi, fade_out_ms=fo, gain_db=gain))
    if "ducking" in plan:
        validate_ducking(plan["ducking"], seen)
    return total, result


def extract(source, cue, output):
    # Use a 48 kHz stereo sample clock measured from first decoded source sample.
    start = cue["source_in_ms"] * 48
    count = cue["duration_ms"] * 48
    filters = ("aresample=48000,aformat=sample_fmts=flt:channel_layouts=stereo,"
               f"atrim=start_sample={start}:end_sample={start+count},asetpts=N/SR/TB")
    subprocess.run(FF + input_args(source) + [
        "-map", "0:a:0", "-vn", "-sn", "-dn", "-af", filters,
        "-t", f"{cue['duration_ms']/1000:.3f}", "-c:a", "pcm_f32le",
        "-f", "f32le", str(output)], check=True, timeout=1800)
    if output.stat().st_size != count * 2 * 4:
        raise ValueError(f"Cue {cue['id']} exceeds decoded source audio; trim or supply a longer asset.")


def decode_check(path, meter=False, hash_frames=False, timeout=1800):
    """Decode all mapped streams once, optionally hash video and meter first audio."""
    cmd = FF + ["-hide_banner", "-nostats"]
    if meter:
        cmd += ["-v", "info"]
    if hash_frames:
        cmd += ["-noautorotate"]
    cmd += input_args(path) + ["-map", "0:V:0"]
    if hash_frames:
        cmd += ["-fps_mode", "passthrough", "-c:v", "rawvideo", "-threads:v", "1",
                "-f", "hash", "-hash", "sha256", "-"]
    if meter or not hash_frames:
        cmd += ["-map", "0:a?"]
        if meter:
            cmd += ["-filter:a:0", "asetpts=PTS-STARTPTS,ebur128=peak=true:framelog=verbose"]
        cmd += ["-f", "null", "-"]
    result = subprocess.run(cmd, capture_output=True, text=True, errors="replace",
                            check=True, timeout=timeout)
    return parse_levels(result.stderr) if meter else None, result.stdout.strip()


def video_hash(path):
    return decode_check(path, hash_frames=True)[1]


def verify(path, expected_ms=None, audio="any", width=None, height=None, max_peak=-1.0,
           *, compare_base=None):
    path = local(path)
    if audio not in ("any", "present", "absent"):
        raise ValueError("audio must be any, present or absent.")
    if expected_ms is not None and (type(expected_ms) is not int or expected_ms <= 0):
        raise ValueError("Expected duration must be positive integer ms.")
    if type(max_peak) not in (int, float) or not math.isfinite(max_peak) or not -60 <= max_peak <= 0:
        raise ValueError("Invalid peak limit.")
    before = revision(path)
    videos, audios = streams(path)
    if len(videos) != 1:
        raise ValueError("Expected exactly one moving video stream.")
    v = videos[0]
    ms = duration_ms(v)
    issues = []
    if expected_ms is not None and abs(ms - expected_ms) > 1:
        issues.append("Video duration differs from expected duration by more than 1 ms.")
    if width is not None and v["width"] != width or height is not None and v["height"] != height:
        issues.append("Video dimensions differ from expected dimensions.")
    if audio == "present" and not audios or audio == "absent" and audios:
        issues.append("Unexpected audio presence.")
    if len(audios) > 1:
        issues.append("Multiple audio streams: review each stream in a full editor.")
    levels, digest = decode_check(path, bool(audios), compare_base is not None)
    if compare_base is not None:
        if not digest or video_hash(compare_base) != digest:
            issues.append("Decoded video frames changed during audio finishing.")
        if audios:
            start = float(audios[0].get("start_time", "nan"))
            if not math.isfinite(start) or abs(start) > .001:
                issues.append("Encoded mix does not start at zero within 1 ms.")
            if abs(duration_ms(audios[0]) - ms) > 25:
                issues.append("Encoded audio duration differs from target by more than 25 ms.")
    if audios:
        peak = levels.get("true_peak_dbfs")
        if peak is None:
            issues.append("True peak could not be measured.")
        elif peak > max_peak:
            issues.append("Encoded true peak exceeds requested limit.")
    if revision(path) != before:
        issues.append("File changed during verification.")
    return {"status": "fail" if issues else "technical_checks_passed",
            "video_ms": ms, "width": v["width"], "height": v["height"],
            "audio_streams": len(audios), "audio_levels": levels, "issues": issues,
            "scope": "Decode, declared dimensions/duration, audio presence and peak; not a creative or sync review."}


def mix(base, plan, assets, output):
    base, output = local(base), Path(output).absolute()
    if output.suffix.lower() != ".mp4" or base.suffix.lower() != ".mp4":
        raise ValueError("Use a prepared MP4 base and MP4 output.")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    total, cues = validate(plan)
    base_version = revision(base)
    videos, audios = streams(base)
    if len(videos) != 1 or abs(float(videos[0].get("start_time", "nan"))) > .001:
        raise ValueError("Use one zero-start video stream.")
    if not math.isfinite(float(videos[0].get("start_time", "nan"))):
        raise ValueError("Video start time unavailable.")
    if duration_ms(videos[0]) != total:
        raise ValueError("Plan duration must match rounded base video duration.")
    if audios and not plan.get("replace_base_audio", False):
        raise ValueError("Base already has audio; explicit replacement is required. Export/include wanted audio as cues.")
    if set(assets) != {c["asset"] for c in cues}:
        raise ValueError("Bind exactly the asset IDs used by the cues.")
    assets = {k: local(v) for k, v in assets.items()}
    with TemporaryDirectory(dir=output.parent) as directory:
        work = Path(directory)
        inputs, graph, by_id = [], [], {}
        # Only identical decoded slices share storage. Gains, fades and delays stay independent.
        slices = {}
        versions = {source: revision(source) for source in set(assets.values())}
        for i, cue in enumerate(cues, 1):
            source = assets[cue["asset"]]
            key = source, cue["source_in_ms"], cue["duration_ms"]
            if key not in slices:
                raw = work / f"cue-{i}.f32"
                extract(source, cue, raw)
                slices[key] = raw
            raw = slices[key]
            inputs += ["-f", "f32le", "-ar", str(RATE), "-ac", "2", *input_args(raw)]
            count = cue["duration_ms"] * 48
            filters = [f"volume={cue['gain_db']}dB"]
            if cue["fade_in_ms"]:
                filters.append(f"afade=t=in:ss=0:ns={cue['fade_in_ms']*48}")
            if cue["fade_out_ms"]:
                fade = cue["fade_out_ms"] * 48
                filters.append(f"afade=t=out:ss={count-fade}:ns={fade}")
            filters.append(f"adelay={cue['start_ms']*48}S:all=1")
            label = f"[a{i}]"
            graph.append(f"[{i}:a:0]" + ",".join(filters) + label)
            by_id[cue["id"]] = label
        if any(revision(source) != version for source, version in versions.items()):
            raise ValueError("Source changed during extraction. Restart with stable inputs.")
        samples = total * 48
        if "ducking" in plan:
            # The bed should span the timeline. Preserve premature EOF for verify().
            labels = duck(graph, plan["ducking"], by_id, samples)
            duration = "duration=first"
        else:
            labels = list(by_id.values())
            duration = f"duration=longest,apad=whole_len={samples}"
        graph.append("".join(labels) +
                     f"amix=inputs={len(labels)}:normalize=0:{duration},atrim=end_sample={samples},"
                     "alimiter=limit=0.8:level=0:latency=1,asetpts=N/SR/TB[mix]")
        tmp = work / "finished.mp4"
        subprocess.run(FF + input_args(base) + inputs + [
            "-filter_complex", ";".join(graph), "-map", "0:V:0", "-map", "[mix]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-map_metadata", "-1",
            "-map_chapters", "-1", "-movflags", "+faststart", str(tmp)], check=True, timeout=1800)
        staged = revision(tmp)
        report = verify(tmp, total, "present", videos[0]["width"], videos[0]["height"],
                        compare_base=base)
        if report["issues"]:
            raise ValueError("Final technical verification failed: " + "; ".join(report["issues"]))
        if (tmp.is_symlink() or revision(tmp) != staged or revision(base) != base_version or
                any(revision(source) != value for source, value in versions.items())):
            raise ValueError("Input or mix changed during verification.")
        os.link(tmp, output)
        report["decoded_video_unchanged"] = True
        return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    m = sub.add_parser("mix")
    m.add_argument("base", type=Path)
    m.add_argument("plan", type=Path)
    m.add_argument("output", type=Path)
    m.add_argument("--asset", action="append", required=True)
    q = sub.add_parser("verify")
    q.add_argument("video", type=Path)
    q.add_argument("--duration-ms", type=int)
    q.add_argument("--audio", choices=("any", "present", "absent"), default="any")
    q.add_argument("--width", type=int)
    q.add_argument("--height", type=int)
    q.add_argument("--max-peak", type=float, default=-1.0)
    args = p.parse_args()
    if args.command == "mix":
        result = mix(args.base, json.loads(args.plan.read_text(encoding="utf-8-sig")),
                     bind(args.asset), args.output)
    else:
        result = verify(args.video, args.duration_ms, args.audio, args.width, args.height, args.max_peak)
    print(json.dumps(result, indent=2, allow_nan=False))
    if result["status"] == "fail":
        raise SystemExit(1)
