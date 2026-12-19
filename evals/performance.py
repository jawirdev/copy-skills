"""Linux microbench. Pass trusted checkout paths. Uses synthetic inputs only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from PIL import Image, ImageDraw, ImageFont


def measure(cmd, work, cwd=None):
    def cpu():
        r = resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime + r.ru_stime

    rss = pcm = png = 0
    cpu0, t = cpu(), time.monotonic()
    with subprocess.Popen(cmd, cwd=cwd, env=dict(os.environ, TMPDIR=str(work)), stdout=subprocess.DEVNULL, start_new_session=True) as p:
        try:
            while p.poll() is None:
                if time.monotonic() - t > 120:
                    raise TimeoutError(cmd[1])
                used = 0
                for stat in Path("/proc").glob("[0-9]*/stat"):
                    try:
                        fields = stat.read_text().rsplit(")", 1)[1].split()
                        if int(fields[2]) == p.pid:
                            used += int(fields[21]) * os.sysconf("SC_PAGE_SIZE")
                    except (OSError, UnicodeError):
                        continue
                rss = max(rss, used)
                try:
                    pcm = max(pcm, sum(f.stat().st_size for f in work.rglob("*.f32")))
                    png = max(png, sum(f.stat().st_size for f in work.rglob("*.png")))
                except FileNotFoundError:
                    pass
                time.sleep(.01)
        finally:
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGKILL)
        if p.returncode:
            raise subprocess.CalledProcessError(p.returncode, cmd)
    return dict(seconds=round(time.monotonic()-t, 4), cpu_s=round(cpu()-cpu0, 4),
                rss_mib=round(rss/2**20, 2), pcm_bytes=pcm, png_bytes=png)


def fixtures(d):
    def ff(*args):
        subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-n", *args], cwd=d, check=True)

    def write(name, obj):
        (d/name).write_text(json.dumps(obj))

    fonts = ["/usr/share/fonts/truetype/dejavu/DejaVu" + face + ".ttf"
             for face in ("Sans", "Sans-Bold", "Serif", "SansMono")]
    page = Image.new("RGB", (1280, 720), "white")
    rows = []
    for i, (word, frame) in enumerate(zip(("Alpha", "Bravo", "Delta", "Motion"), (78, 30, 78, 60))):
        y = 40 + 150*i
        ImageDraw.Draw(page).text((100, y), word, fill="black", font=ImageFont.truetype(fonts[0], 72))
        rows.append(dict(id=word, path="type.mp4", frame=frame, text=word, box=[50, y, 600, 125]))
    page.save(d/"page.png")
    ff("-loop", "1", "-framerate", "30", "-i", "page.png", "-t", "3", "-c:v", "libx264",
       "-pix_fmt", "yuv420p", "type.mp4")
    ff("-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30:d=3", "-c:v", "libx264", "base.mp4")
    ff("-f", "lavfi", "-i", "sine=sample_rate=48000:duration=4", "tone.wav")
    ff("-i", "base.mp4", "-i", "tone.wav", "-t", "3", "-c:v", "copy", "-c:a", "aac", "av.mp4")
    write("font.json", dict(samples=rows, fonts=fonts))
    write("audit.json", dict(width=1280, height=720, frames=90, fps=30, audio="present"))
    write("mix.json", dict(version=1, duration_ms=3000, cues=[
        dict(id=str(i), asset="a", start_ms=i*50, duration_ms=2400,
             source_in_ms=(i % 2)*200, gain_db=-24) for i in range(8)]))
    write("move.json", [dict(id=str(i), asset="a", start_ms=0, end_ms=3000, radius=.15,
          keys=[dict(ms=j*3000, height=.36, x=.25+.5*j, y=.25+i*.24, angle=7, blur=2)
                for j in (0, 1)]) for i in range(3)])
    write("fx.json", [dict(id="live", asset="a", start_ms=0, end_ms=600,
          keys=[dict(ms=j*600, height=1, sweep=j, shine=j, reveal=.5+j*.5) for j in (0, 1)])])


def run(root, d, name):
    scripts = root/"skills/copy-skills/scripts"
    with TemporaryDirectory(dir=d) as work:
        dest = Path(work)/("out.mp4" if name in ("move", "fx", "mix") else "result.json")
        args = {"move": ["layers", "base.mp4", "move.json", dest, "--asset", "a=page.png"],
                "fx": ["layers", "base.mp4", "fx.json", dest, "--asset", "a=page.png"],
                "font": ["font_review", "font.json", dest],
                "mix": ["finish", "mix", "base.mp4", "mix.json", dest, "--asset", "a=tone.wav"],
                "audit": ["render_audit", "final", "av.mp4", "audit.json", dest]}[name]
        result = measure([sys.executable, "-B", scripts/(args[0]+".py"), *args[1:]], Path(work), d)
        result.update(case=name, checkout=root.name, sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
        if name == "font":
            assert len(json.loads(dest.read_text())["accepted_samples"]) == 4
        print(json.dumps(result), flush=True)
        return result["sha256"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", type=Path, nargs="+")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--cases", nargs="+", default=["font", "move", "fx", "mix", "audit"])
    args = parser.parse_args()
    roots = [p.resolve(strict=True) for p in args.roots]
    with TemporaryDirectory() as tmp:
        fixtures(Path(tmp))
        for case in args.cases:
            hashes = {run(root, Path(tmp), case) for i in range(args.runs)
                      for root in (roots if i%2 == 0 else roots[::-1])}
            if len(hashes) != 1:
                raise SystemExit(f"Output mismatch for {case}")
