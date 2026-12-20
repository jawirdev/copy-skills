"""Independent CFR MP4 and render-part audit for any local renderer.

Reports technical evidence only. Does not execute render jobs, join media,
verify scene identity, or repair a failed output. All inputs are local.
"""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess

from finish import decode_check, streams, local, input_args
from media_contract import manifest_path, revision, MAX_SECONDS, PROBE_LIMIT, checked_stream, dimensions, rate, timeline

TIMEOUT = 180


def plan(spec):
    if not isinstance(spec, dict) or set(spec) - {
            "fps", "frames", "width", "height", "audio",
            "audio_start_ms", "audio_duration_ms", "audio_tolerance_ms"}:
        raise ValueError("Unknown audit plan fields.")
    fps = rate(spec.get("fps"))
    w,h,n = (spec.get(k) for k in ("width","height","frames"))
    dimensions(w, h)
    timeline(fps, n)
    if spec.get("audio") not in ("present","absent","any"):
        raise ValueError("Declare audio presence.")
    for k,lo,hi in (("audio_start_ms",-1000,MAX_SECONDS*1000),
                    ("audio_duration_ms",1,MAX_SECONDS*1000+1000),
                    ("audio_tolerance_ms",0,1000)):
        if k in spec and (type(spec[k]) is not int or not lo<=spec[k]<=hi):
            raise ValueError(f"Invalid {k}.")
    if spec["audio"]!="present" and set(spec)&{"audio_start_ms","audio_duration_ms","audio_tolerance_ms"}:
        raise ValueError("Explicit audio expectations require audio: present.")
    return fps


def probe_frames(path):
    # Integer PTS ticks avoid false errors from decimal timestamps and 29.97 fps.
    args=["ffprobe","-v","error",*input_args(path),"-select_streams","V:0",
          *PROBE_LIMIT,"-show_frames","-show_streams","-show_entries",
          "stream=nb_read_packets,width,height,codec_name,pix_fmt,time_base,duration_ts,sample_aspect_ratio,"
          "color_range,color_space,color_transfer,color_primaries:"
          "stream_side_data=rotation:frame=best_effort_timestamp",
          "-of","json"]
    return json.loads(subprocess.check_output(args,timeout=TIMEOUT))


def sha256(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()


def audit(path,spec,peak=True):
    fps=plan(spec)
    path=local(path)
    if path.suffix.lower()!=".mp4":
        raise ValueError("Audit supports prepared CFR MP4 files.")
    before=path.stat()
    data=probe_frames(path)
    v = checked_stream(data)
    videos,audios=streams(path)
    if len(videos)!=1:
        raise ValueError("Expected exactly one moving video stream.")
    issues=[]
    tb=Fraction(v["time_base"])
    if tb<=0 or tb>=1/(4*fps):
        raise ValueError("Video clock is unavailable or too coarse to verify the grid.")
    pts=[int(f["best_effort_timestamp"]) for f in data["frames"]]
    n=spec["frames"]
    if len(pts)!=n:
        issues.append(f"decoded_frame_count: expected {n}, got {len(pts)}")
    if not pts or pts[0]!=0:
        issues.append("video_not_zero_start")
    if any(b<=a for a,b in zip(pts,pts[1:])):
        issues.append("nonincreasing_video_pts")
    errors=[abs(p*tb-Fraction(i)/fps) for i,p in enumerate(pts)]
    worst=max(errors,default=Fraction(0))
    # Permit at most one actual container tick of rounding, never a missing frame.
    if worst>tb:
        issues.append("video_pts_off_grid")
    if (v["width"],v["height"])!=(spec["width"],spec["height"]):
        issues.append("unexpected_dimensions")
    if (v.get("sample_aspect_ratio","1:1") not in ("1:1","N/A")
            or any(float(d.get("rotation",0))%360 for d in v.get("side_data_list",[]))):
        issues.append("nonupright_or_nonsquare_pixels")
    expected=Fraction(n)/fps
    video_duration=Fraction(int(v["duration_ts"]))*tb
    if abs(video_duration-expected)>tb:
        issues.append("video_stream_duration_mismatch")
    if (spec["audio"]=="present" and not audios or spec["audio"]=="absent" and audios
            or len(audios)>1):
        issues.append("unexpected_audio_stream_count")
    audio=None
    if len(audios)==1:
        a=audios[0]
        start=Fraction(a["start_time"])*1000
        duration=Fraction(int(a["duration_ts"]))*Fraction(a["time_base"])*1000
        tolerance=spec.get("audio_tolerance_ms",25)
        target_start=spec.get("audio_start_ms",0)
        target_duration=spec.get("audio_duration_ms",expected*1000)
        if abs(start-target_start)>tolerance:
            issues.append("audio_start_mismatch")
        if abs(duration-target_duration)>tolerance:
            issues.append("audio_stream_duration_mismatch")
        audio={"start_ms":float(start),"duration_ms":float(duration),
               "end_minus_video_ms":float(start+duration-video_duration*1000),
               "tolerance_ms":tolerance}
    # Full decode catches errors not expressed by stream metadata.
    levels,_=decode_check(path, meter=peak and len(audios)==1, timeout=TIMEOUT)
    if levels is not None:
        true_peak=levels.get("true_peak_dbfs")
        audio["true_peak_dbfs"]=true_peak
        if true_peak is None or true_peak>-1:
            issues.append("true_peak_unverified_or_above_minus_1_dbfs")
    digest=sha256(path)
    after=path.stat()
    if (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)!=(
            after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns):
        issues.append("file_changed_during_audit")
    return {"status":"fail" if issues else "technical_checks_passed",
            "issues":issues,"sha256":digest,"decoded_frames":len(pts),
            "expected_frames":n,"fps":str(fps),"time_base":str(tb),
            "max_grid_error_ms":float(worst*1000),"video_duration_ms":float(video_duration*1000),
            "audio":audio,"stream_signature":{k:v.get(k) for k in (
                "width","height","codec_name","pix_fmt","time_base","sample_aspect_ratio",
                "color_range","color_space","color_transfer","color_primaries")},
            "scope":"Frame grid, stream timing, dimensions, decode and optional peak only; not scene identity, smoothness or cue sync."}


def parts(manifest,directory,allow_roots=()):
    if not isinstance(manifest,dict) or set(manifest)!={"plan","revision","parts"}:
        raise ValueError("Supply plan, revision and parts.")
    spec=manifest["plan"]
    plan(spec)
    rev=manifest["revision"]
    if not isinstance(rev,str) or not rev or len(rev)>200:
        raise ValueError("Supply the frozen production revision or plan fingerprint.")
    entries=manifest["parts"]
    if not isinstance(entries,list) or not 1<=len(entries)<=128:
        raise ValueError("Use 1–128 ordered video-only render parts.")
    cursor=0
    ids=set()
    files=set()
    paths=[]
    identities=set()
    for p in entries:
        if (not isinstance(p,dict) or set(p)!={"id","path","start","end","exit_code","revision"}
                or not isinstance(p["id"],str) or not p["id"] or p["id"] in ids
                or not isinstance(p["path"],str) or not p["path"]
                or type(p["start"]) is not int or type(p["end"]) is not int
                or not cursor==p["start"]<p["end"]<=spec["frames"]
                or p["exit_code"] is not None and type(p["exit_code"]) is not int):
            raise ValueError("Parts must have unique IDs, ordered contiguous half-open frame ranges and recorded process status.")
        path=manifest_path(directory,p["path"],allow_roots)
        paths.append(path)
        if path.is_file():
            identity=revision(path)[:2]
            if identity[1] and identity in identities:
                raise ValueError("Do not reuse a part file for multiple ranges.")
            identities.add(identity)
        if path in files:
            raise ValueError("Do not reuse a part path for multiple ranges.")
        files.add(path)
        ids.add(p["id"])
        cursor=p["end"]
    if cursor!=spec["frames"]:
        raise ValueError("Parts must cover the entire target frame range exactly once.")
    results=[]
    signature=None
    verified=[]
    for p,path in zip(entries,paths):
        result={k:p[k] for k in ("id","start","end")}
        if p["exit_code"]!=0 or p["revision"]!=rev:
            result.update(status="fail",issues=["failed_or_unconfirmed_process_or_revision"])
        else:
            try:
                part_spec={k:spec[k] for k in ("width","height","fps")}
                part_spec.update(frames=p["end"]-p["start"],audio="absent")
                before=revision(path)
                result.update(audit(path,part_spec,peak=False))
                if result["status"]=="technical_checks_passed":
                    verified.append((p,path,before,result))
                    if signature is None:
                        signature=result["stream_signature"]
                    elif signature!=result["stream_signature"]:
                        result["status"]="fail"
                        result["issues"].append("part_stream_signature_mismatch")
            except (OSError,ValueError,KeyError,TypeError,IndexError,subprocess.SubprocessError) as exc:
                result.update(status="fail",issues=[type(exc).__name__+": "+str(exc)])
        results.append(result)
    # The first part may be replaced while later parts are still decoding.
    for p,path,before,result in verified:
        try:
            unchanged = (directory/p["path"]).resolve(strict=True)==path and revision(path)==before
        except (OSError,RuntimeError):
            unchanged = False
        if not unchanged:
            result["status"]="fail"
            result.setdefault("issues",[]).append("part_changed_during_batch")
    retry=[{"id":p["id"],"start":p["start"],"end":p["end"]} for p in results
           if p["status"]!="technical_checks_passed"]
    return {"status":"fail" if retry else "parts_technical_checks_passed",
            "revision":rev,"parts":results,"retry_ranges":retry,
            "scope":"Checks declared ranges and process results, actual local frame grids, hashes and stream signatures. Does not prove content order, concat compatibility or safe reuse after plan changes; recheck final export."}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="mode",required=True)
    final=sub.add_parser("final")
    final.add_argument("video",type=Path)
    final.add_argument("plan",type=Path)
    final.add_argument("report",type=Path)
    chunks=sub.add_parser("parts")
    chunks.add_argument("manifest",type=Path)
    chunks.add_argument("report",type=Path)
    chunks.add_argument("--allow-root",type=Path,action="append",default=[])
    a=parser.parse_args()
    if a.mode=="final":
        result=audit(a.video,json.loads(a.plan.read_text(encoding="utf-8-sig")))
    else:
        result=parts(json.loads(a.manifest.read_text(encoding="utf-8-sig")),a.manifest.resolve().parent,a.allow_root)
    with a.report.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
    raise SystemExit(1 if result["status"]=="fail" else 0)
