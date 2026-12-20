"""Optional trusted-project bridge for installed Remotion/HyperFrames CLIs.

No installation or cloud render. NOT a sandbox: projects execute code.
Use an isolated, network-restricted host for private material.
"""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from media_contract import revision, PROBE_LIMIT, checked_stream, timeline

SCRIPTS = Path(__file__).resolve().parent
SAFE_ENV = ("PATH", "HOME", "USER", "LOGNAME", "TMPDIR", "TMP", "TEMP",
            "LANG", "LC_ALL", "TZ", "XDG_CACHE_HOME", "XDG_CONFIG_HOME",
            "DISPLAY", "XAUTHORITY", "SSL_CERT_FILE", "SSL_CERT_DIR")


def within(path, root):
    p = (root / path).resolve(strict=True)
    if not p.is_relative_to(root) or not p.is_file():
        raise ValueError("Expected a local file inside the trusted project.")
    return p


def validate(spec):
    allowed = {"engine", "width", "height", "fps", "frames", "audio", "entry", "composition", "props"}
    if not isinstance(spec, dict) or set(spec) - allowed:
        raise ValueError("Unknown render plan properties.")
    engine = spec.get("engine")
    if engine not in ("remotion", "hyperframes"):
        raise ValueError("Choose remotion or hyperframes.")
    w,h,fps,frames = (spec.get(k) for k in ("width","height","fps","frames"))
    if (any(type(v) is not int for v in (w,h,fps,frames)) or min(w,h) < 16
            or w % 2 or h % 2 or max(w,h)>3840 or w*h>3840*2160
            or not 1<=fps<=60):
        raise ValueError("Use bounded even dimensions, integer 1–60 fps, and <=10 minutes.")
    timeline(fps, frames)
    if spec.get("audio") not in ("present","absent","any"):
        raise ValueError("Declare expected audio presence.")
    if engine == "remotion":
        if not isinstance(spec.get("entry"),str) or not spec["entry"]:
            raise ValueError("Remotion needs a local entry point.")
        if not isinstance(spec.get("composition"),str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}",spec["composition"]):
            raise ValueError("Use an explicit composition ID.")
        if "props" in spec and (not isinstance(spec["props"],str) or not spec["props"]):
            raise ValueError("Props must be a local JSON file path.")
    elif set(spec)&{"entry","composition","props"}:
        raise ValueError("HyperFrames uses the project's index.html.")
    return spec


def executable(project,engine):
    modules=(project/"node_modules").resolve(strict=True)
    if not modules.is_relative_to(project):
        raise ValueError("External node_modules is not supported.")
    binary=(modules/".bin"/engine).resolve(strict=True)
    if not binary.is_relative_to(modules) or not binary.is_file() or not os.access(binary,os.X_OK):
        raise ValueError("CLI must be executable and resolve inside project node_modules.")
    return binary


def command(project,spec,output):
    validate(spec)
    binary=executable(project,spec["engine"])
    if spec["engine"]=="remotion":
        entry=within(spec["entry"],project)
        if entry.suffix.lower() not in (".js",".jsx",".ts",".tsx"):
            raise ValueError("Use a local JS/TS entry.")
        cmd=[str(binary),"render",str(entry),spec["composition"],str(output),
             "--codec=h264","--pixel-format=yuv420p","--concurrency=1","--overwrite=false"]
        if "props" in spec:
            props=within(spec["props"],project)
            if props.suffix.lower()!=".json" or props.stat().st_size>1024*1024:
                raise ValueError("Use a local JSON props file of at most 1 MB.")
            json.loads(props.read_text(encoding="utf-8"))
            cmd+=["--props="+str(props)]
        return cmd
    within("index.html",project)
    return [str(binary),"render",str(project),"--output",str(output),
            "--fps",str(spec["fps"]),"--quality","high","--workers","1",
            "--strict","--no-best-effort","--refuse-outside-files"]


def run(cmd,cwd,timeout,env=None,capture=False):
    # Terminate the process group on timeout; supports POSIX hosts.
    if env is None:
        env={k:os.environ[k] for k in SAFE_ENV if k in os.environ}
        env.update(CI="1",DO_NOT_TRACK="1")
    with subprocess.Popen(cmd,cwd=cwd,env=env,stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE if capture else None,
                          start_new_session=True) as p:
        try:
            stdout,_=p.communicate(timeout=timeout)
        except (subprocess.TimeoutExpired,KeyboardInterrupt):
            try:
                os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.wait(timeout=5)
            raise
        if p.returncode:
            raise subprocess.CalledProcessError(p.returncode,cmd)
        return stdout


def inspect(path,spec,timeout=120):
    """Check actual frame count, presentation grid, format and full decode."""
    validate(spec)
    path=Path(path).resolve(strict=True)
    cmd=["ffprobe","-v","error","-protocol_whitelist","file","-i",str(path),
         "-select_streams","V:0",*PROBE_LIMIT,"-show_frames","-show_streams",
         "-show_entries","stream=nb_read_packets,codec_name,pix_fmt,width,height,sample_aspect_ratio:"
         "stream_side_data=rotation:frame=best_effort_timestamp_time","-of","json"]
    data=json.loads(run(cmd,path.parent,timeout,capture=True))
    v = checked_stream(data)
    if (v["codec_name"]!="h264" or v["pix_fmt"]!="yuv420p"
            or v.get("sample_aspect_ratio","1:1") not in ("1:1","N/A")
            or any(float(d.get("rotation",0))%360!=0 for d in v.get("side_data_list",[]))):
        raise ValueError("Expected upright square-pixel H.264 yuv420p output.")
    if (v["width"],v["height"])!=(spec["width"],spec["height"]):
        raise ValueError("Encoded dimensions differ from plan.")
    timestamps=[float(f["best_effort_timestamp_time"]) for f in data["frames"]]
    if len(timestamps)!=spec["frames"]:
        raise ValueError(f"Expected {spec['frames']} decoded frames; got {len(timestamps)}.")
    if any(not math.isfinite(t) or abs(t-i/spec["fps"])>.0011 for i,t in enumerate(timestamps)):
        raise ValueError("Encoded frame timing differs from declared zero-start CFR grid.")
    duration=round(spec["frames"]*1000/spec["fps"])
    check=[sys.executable,str(SCRIPTS/"finish.py"),"verify",str(path),
           "--duration-ms",str(duration),"--width",str(spec["width"]),
           "--height",str(spec["height"]),"--audio",spec["audio"]]
    report=json.loads(run(check,path.parent,timeout,capture=True))
    if report["status"]!="technical_checks_passed":
        raise ValueError("Final technical verification failed.")
    report.update(decoded_frames=len(timestamps),expected_fps=spec["fps"],verified_frame_grid=True)
    return report


def render(project,spec,output,trusted=False,timeout=300):
    if trusted is not True:
        raise PermissionError("Explicit trusted-project approval is required to execute project code.")
    if os.name!="posix":
        raise OSError("External bridge currently supports POSIX hosts only.")
    if type(timeout) is not int or not 10<=timeout<=1800:
        raise ValueError("Use a render timeout of 10–1800 seconds.")
    validate(spec)
    project=Path(project).resolve(strict=True)
    if not project.is_dir():
        raise ValueError("Supply a local project directory.")
    output=Path(output).absolute()
    parent=output.parent.resolve(strict=True)
    output=parent/output.name
    if output.suffix.lower()!=".mp4" or output.is_relative_to(project):
        raise ValueError("Use a new MP4 outside the project directory.")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    if not shutil.which("ffprobe") or not shutil.which("ffmpeg"):
        raise FileNotFoundError("FFmpeg and ffprobe are needed for verification.")
    start=time.monotonic()
    with TemporaryDirectory(dir=parent) as temp:
        stage=Path(temp)/"render.mp4"
        cmd=command(project,spec,stage)
        run(cmd,project,timeout)
        if stage.is_symlink() or not stage.is_file() or stage.stat().st_size==0:
            raise ValueError("Renderer did not produce a regular MP4.")
        before=revision(stage)
        report=inspect(stage,spec)
        if stage.is_symlink() or revision(stage)!=before:
            raise ValueError("Output changed during inspection.")
        os.link(stage,output)
    report.update(engine=spec["engine"],elapsed_s=round(time.monotonic()-start,3),
                  scope="Technical checks only; inspect content and audio sync independently.")
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("project",type=Path)
    p.add_argument("plan",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--trusted-project",action="store_true")
    p.add_argument("--timeout",type=int,default=300)
    a=p.parse_args()
    spec=json.loads(a.plan.read_text(encoding="utf-8-sig"))
    print(json.dumps(render(a.project,spec,a.output,a.trusted_project,a.timeout),indent=2))
