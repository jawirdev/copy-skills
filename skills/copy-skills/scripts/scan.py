"""Write timed review cues for a local video. Requires ffmpeg and ffprobe."""
import argparse
import csv
import json
import re
import subprocess
from pathlib import Path

from media_contract import revision, watch_pipes


def blocks(source, stream, filters):
    """Read one filter metadata block per frame, preserving presentation time."""
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-copyts",
           "-protocol_whitelist", "file", "-i", str(source), "-map", f"0:{stream}",
           "-sn", "-dn", "-af" if filters.startswith("a") else "-vf",
           filters + "=mode=print:file=-", "-f", "null", "-"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True) as process, \
            watch_pipes((process,), 180) as progress:
        frame = {}
        for line in process.stdout:
            if line.startswith("frame:"):
                progress()
                if frame:
                    yield frame
                match = re.search(r"pts:\s*(-?\d+)", line)
                frame = {"pts": int(match[1]) if match else None}
            elif "=" in line:
                key, value = line.strip().split("=", 1)
                frame[key] = value
        if process.wait():
            raise RuntimeError("Decode failed. Discard the incomplete scan.")
        if frame:
            yield frame


def scan(source, out):
    source = source.resolve(strict=True)
    if not source.is_file():
        raise ValueError("Provide a regular local video file.")
    before = revision(source)
    fields = ("format=start_time,duration:stream=index,codec_type,codec_name,"
              "width,height,sample_aspect_ratio,display_aspect_ratio,avg_frame_rate,"
              "r_frame_rate,start_time,duration,nb_frames,sample_rate,channels:"
              "stream_disposition=attached_pic:stream_side_data=rotation")
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-show_entries",
        fields, "-of", "json", str(source)], timeout=180))
    streams = info["streams"]
    video = next((s for s in streams if s["codec_type"] == "video" and
                  not s.get("disposition", {}).get("attached_pic")), None)
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    if not video:
        raise ValueError("No moving video stream.")
    origin = info.get("format", {}).get("start_time")
    zero = round(float(origin) * 1_000_000) if origin is not None else None

    def time_ms(block):
        if zero is not None and block["pts"] is not None:
            return (block["pts"] - zero) / 1000
        return ""

    out.mkdir(parents=True, exist_ok=False)
    counts = {"frames": 0, "audio_windows": 0}
    vf = "scale=160:90:flags=area,format=yuv444p,settb=AVTB,signalstats,metadata"
    with (out / "frames.csv").open("w", newline="", encoding="utf-8") as f:
        rows = csv.writer(f)
        rows.writerow(["frame", "pts_us", "time_ms", "y_diff", "u_diff", "v_diff"])
        for i, block in enumerate(blocks(source, video["index"], vf)):
            diffs = [block["lavfi.signalstats." + c + "DIF"] for c in "YUV"]
            rows.writerow([i, block["pts"], time_ms(block), *diffs])
            counts["frames"] += 1
    if not counts["frames"]:
        raise ValueError("No video frames decoded.")
    if audio:
        af = ("aresample=48000,asetnsamples=n=480:p=0,asettb=1/1000000,"
              "astats=metadata=1:reset=1:measure_perchannel=none:"
              "measure_overall=Peak_level+RMS_level,ametadata")
        with (out / "audio.csv").open("w", newline="", encoding="utf-8") as f:
            rows = csv.writer(f)
            rows.writerow(["pts_us", "time_ms", "peak_dbfs", "rms_dbfs"])
            for block in blocks(source, audio["index"], af):
                rows.writerow([block["pts"], time_ms(block),
                               block["lavfi.astats.Overall.Peak_level"],
                               block["lavfi.astats.Overall.RMS_level"]])
                counts["audio_windows"] += 1
    if revision(source) != before:
        raise ValueError("Source changed. Discard incomplete scan.")
    info.update(counts, origin_us=zero, video_index=video["index"],
                audio_index=audio["index"] if audio else None)
    (out / "scan.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("new_output_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(scan(args.source, args.new_output_dir)))
