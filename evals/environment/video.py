"""Synthetic native video acceptance test. Never opens a user project."""
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import wave

from PIL import Image, ImageDraw, ImageFont, features, __version__

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/copy-skills/scripts"))
import audio
import finish
import render_audit
import roughcut
import scan


def require(ok, detail):
    if not ok:
        raise RuntimeError(detail)


def run(*args):
    return subprocess.check_output(args, timeout=45, stdin=subprocess.DEVNULL)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def inventory():
    print(platform.system(), platform.machine(), platform.python_version(), "Pillow", __version__,
          "FreeType", features.version("freetype2"), flush=True)
    for tool in ("ffmpeg", "ffprobe"):
        path = Path(shutil.which(tool)).resolve(strict=True)
        version = run(str(path), "-version").decode(errors="replace")
        print(tool, digest(path), version, flush=True)
        if os.getenv("GITHUB_ACTIONS"):
            require("version 9.1" in version.splitlines()[0], "Review changed build")
    for label, args, target in (("CAF demux", "-demuxers", "caf"), ("setts BSF", "-bsfs", "setts")):
        present = target in run("ffmpeg", "-hide_banner", args).decode().split()
        print(label, "enabled" if present else "disabled")
        if os.getenv("GITHUB_ACTIONS") and platform.system() == "Linux":
            require(not present, "Unexpected component "+label)
    print(run("ffmpeg", "-L").decode(errors="replace").splitlines()[:3])


def fixture(work):
    fonts = {"Windows": Path(os.getenv("WINDIR", "C:/Windows"))/"Fonts/arial.ttf",
             "Darwin": Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
             "Linux": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")}
    font = ImageFont.truetype(str(fonts[platform.system()]), 26)
    clips, events = [], []
    for i in range(2):
        image = Image.new("RGB", (256, 144), "black")
        ImageDraw.Draw(image).text((12 + 96*i, 50), "Édit 01", font=font, fill="white")
        path = work/f"café {i}.png"
        image.save(path)
        clips.append(path)
        events.append(dict(id=f"S{i}", start_ms=i*1000, end_ms=(i+1)*1000))
    tone = work/"音声 test.wav"
    with wave.open(str(tone), "wb") as f:
        f.setparams((1, 2, 48000, 0, "NONE", "NONE"))
        f.writeframes(b"".join(struct.pack("<h", int(8000*math.sin(2*math.pi*440*i/48000)))
                               for i in range(96000)))
    base, final = work/"préview.mp4", work/"結果 final.mp4"
    roughcut.render(dict(target_ms=2000, events=events), clips, base, 256, 144, 24)
    plan = dict(version=1, duration_ms=2000, cues=[
        dict(id="A01", asset="tone", start_ms=0, source_in_ms=0, duration_ms=2000,
             gain_db=-6, fade_in_ms=20, fade_out_ms=20)])
    mix = finish.mix(base, plan, {"tone": tone}, final)
    require(mix["decoded_video_unchanged"], "Mix changed video")
    result = render_audit.audit(final, dict(width=256, height=144, frames=48, fps=24, audio="present"))
    require(result["status"] == "technical_checks_passed", result["issues"])
    require(-30 < result["audio"]["true_peak_dbfs"] < -5, "Missing or unexpected tone")
    raw = run("ffmpeg", "-v", "error", "-xerror", "-protocol_whitelist", "file", "-i", str(final),
              "-an", "-pix_fmt", "gray", "-f", "rawvideo", "pipe:1")
    size = 256*144
    require(len(raw) == size*48, "Truncated video")
    centers = []
    for n in range(48):
        xs = [i % 256 for i, v in enumerate(raw[n*size:(n+1)*size]) if v > 160]
        require(len(xs) > 100, "Missing text")
        center = sum(xs)/len(xs)
        require(abs(center - (48 if n < 24 else 144)) < 18, "Wrong encoded shot or cut frame")
        centers.append(round(center, 1))
    try:
        finish.mix(base, plan, {"tone": tone}, final)
    except FileExistsError:
        pass
    else:
        raise RuntimeError("Reused occupied output")
    require(digest(final) == result["sha256"], "Output changed")
    require(len(list(work.iterdir())) == 5, "Staging leak")
    counts = scan.scan(final, work/"scan")
    require(counts["frames"] == 48 and counts["audio_windows"] >= 199, "Incomplete native scan")
    require(audio.onsets(work/"scan")["audio_status"] == "candidate_only", "Lost audio scan")
    require(audio.measure(final)["audio_status"] == "measured", "Unmeasured audio")
    print(json.dumps(dict(scan=counts, frames=result["decoded_frames"], grid_ms=result["max_grid_error_ms"],
                          audio=result["audio"], cut_x=[centers[23], centers[24]],
                          font=font.getname()[0], scratch_files_bytes=sum(f.stat().st_size for f in work.rglob("*") if f.is_file()),
                          output_preserved=True)))


if __name__ == "__main__":
    inventory()
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="Édit 東京 ") as temp:
        print("Available bytes", shutil.disk_usage(temp).free, "logical CPUs", os.cpu_count())
        fixture(Path(temp))
    if os.name == "posix":
        import resource
        divisor = 1024 if sys.platform == "darwin" else 1
        print("Largest child RSS KiB", round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / divisor))
    print("Native fixture passed, elapsed seconds", round(time.monotonic()-start, 3))
