"""Inspect sampled screen-space motion; compare easing on the actual frame grid.

No optical flow, automatic quality score, or universal smoothness threshold.
"""
import argparse
import json
import math
from pathlib import Path

from media_contract import MAX_FRAMES, rate


def finite(value,lo,hi):
    if type(value) not in (int,float) or not math.isfinite(value) or not lo<=value<=hi:
        raise ValueError(f"Expected finite number in [{lo}, {hi}].")
    return float(value)


def analyze(spec):
    if not isinstance(spec,dict) or set(spec)-{"fps","width","height","source","samples","limits"}:
        raise ValueError("Unknown trajectory properties.")
    fps=rate(spec.get("fps"))
    w,h=spec.get("width"),spec.get("height")
    if any(type(v) is not int or not 16<=v<=7680 for v in (w,h)):
        raise ValueError("Use actual target dimensions.")
    if spec.get("source") not in ("planned","measured","simulated"):
        raise ValueError("Label samples planned, measured or simulated.")
    samples=spec.get("samples")
    if not isinstance(samples,list) or not 2<=len(samples)<=MAX_FRAMES:
        raise ValueError("Supply 2–36000 ordered per-frame samples for one visible layer.")
    limits=spec.get("limits",{})
    bounds={"step_diagonal_pct":10000,"scale_step_pct":1000000,"rotation_step_deg":36000,
            "velocity_change_px_s":100000000}
    if not isinstance(limits,dict) or set(limits)-set(bounds):
        raise ValueError("Unknown project-specific review limit.")
    limits={k:finite(v,0,bounds[k]) for k,v in limits.items()}
    last=-1
    for s in samples:
        if (not isinstance(s,dict) or set(s)-{"frame","x","y","scale","rotation_deg","break_before","boundary"}
                or type(s.get("frame")) is not int or not last<s["frame"]<=10000000
                or type(s.get("break_before",False)) is not bool
                or type(s.get("boundary",False)) is not bool):
            raise ValueError("Use increasing frame indices; mark intended breaks explicitly.")
        for k in ("x","y"):
            finite(s.get(k),-100,100)
        finite(s.get("scale"),.0001,1000)
        finite(s.get("rotation_deg"),-100000,100000)
        last=s["frame"]
    pairs=[]
    skipped=[]
    previous=None
    diag=math.hypot(w,h)
    for a,b in zip(samples,samples[1:]):
        i,j=a["frame"],b["frame"]
        if b.get("break_before",False) or j!=i+1:
            skipped.append({"from":i,"to":j,"reason":"intentional_break" if b.get("break_before",False) else "missing_samples"})
            previous=None
            continue
        dx=(b["x"]-a["x"])*w
        dy=(b["y"]-a["y"])*h
        vx,vy=dx*float(fps),dy*float(fps)
        step=math.hypot(dx,dy)
        # Rotation samples must be unwrapped; use an explicit cut for a reset.
        metrics={"step_diagonal_pct":100*step/diag,
                 "scale_step_pct":100*abs(b["scale"]/a["scale"]-1),
                 "rotation_step_deg":abs(b["rotation_deg"]-a["rotation_deg"]),
                 "velocity_change_px_s":None if previous is None else math.hypot(vx-previous[0],vy-previous[1])}
        item={"from":i,"to":j,"time_ms":float(j/fps*1000),
              "boundary":b.get("boundary",False),"dx_px":dx,"dy_px":dy,
              "step_px":step,"speed_px_s":math.hypot(vx,vy),**metrics,
              "review_flags":[k for k,v in limits.items() if metrics[k] is not None and metrics[k]>v]}
        pairs.append(item)
        previous=(vx,vy)
    top={}
    for key in ("step_px","scale_step_pct","rotation_step_deg","velocity_change_px_s"):
        usable=[p for p in pairs if p[key] is not None]
        top[key]=sorted(usable,key=lambda p:p[key],reverse=True)[:5]
    return {"source":spec["source"],"fps":str(fps),"pairs_checked":len(pairs),
            "status":"review_required" if pairs else "insufficient_evidence",
            "skipped":skipped,"largest_changes":top,"boundary_pairs":[p for p in pairs if p["boundary"]],
            "flagged_pairs":[p for p in pairs if p["review_flags"]],
            "scope":"Adjacent sampled positions of one layer; no calibrated smoothness score. Inspect encoded frames and playback."}


def easing(name,t):
    t=max(0,min(1,t))
    if name=="linear":
        return t
    if name=="smoothstep":
        return t*t*(3-2*t)
    if name=="cubic_in_out":
        return 4*t**3 if t<.5 else 1-(-2*t+2)**3/2
    if name=="smootherstep":
        return t**3*(t*(6*t-15)+10)
    raise ValueError("Unknown comparison curve.")


def simulate(spec):
    if not isinstance(spec,dict) or set(spec)!={"width","height","dx","dy","variants"}:
        raise ValueError("Use dimensions, normalized dx/dy and variants.")
    dx,dy=finite(spec["dx"],-10,10),finite(spec["dy"],-10,10)
    variants=spec["variants"]
    if not isinstance(variants,list) or not 1<=len(variants)<=24:
        raise ValueError("Supply 1–24 alternatives.")
    results=[]
    for v in variants:
        if not isinstance(v,dict) or set(v)!={"fps","duration_ms","curve"}:
            raise ValueError("Each variant needs fps, duration_ms and curve.")
        fps=rate(v["fps"])
        duration=finite(v["duration_ms"],1,10000)
        n=math.ceil(duration*float(fps)/1000)
        samples=[]
        for i in range(n+1):
            q=easing(v["curve"],i/float(fps)*1000/duration)
            samples.append(dict(frame=i,x=dx*q,y=dy*q,scale=1,rotation_deg=0))
        r=analyze(dict(width=spec["width"],height=spec["height"],fps=v["fps"],
                       source="simulated",samples=samples))
        largest=r["largest_changes"]["step_px"][0]
        results.append(dict(v,max_step_px=largest["step_px"],
                            max_step_diagonal_pct=largest["step_diagonal_pct"],
                            max_step_ends_at_ms=largest["time_ms"]))
    return {"variants":results,"scope":"Numerical zero-phase curve comparison only. Actual transition phase, composition, blur, reference intent and playback may change the result."}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("trajectory","compare"))
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    spec=json.loads(a.input.read_text(encoding="utf-8-sig"))
    result=analyze(spec) if a.mode=="trajectory" else simulate(spec)
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
