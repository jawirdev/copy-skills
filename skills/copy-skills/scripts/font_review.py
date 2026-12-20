"""Review one typography role using multiple known-text local crops.

Rank only available local fonts. No font identification guarantee, OCR,
downloads, automatic missing-glyph detection or complex shaping claims.
"""
import argparse
from media_contract import manifest_path
import json
from pathlib import Path
import statistics

from PIL import Image
from match_font import rank_many
from measure import frames, isolate

MAX_FONTS=16
MAX_SAMPLES=6


def load_samples(spec, directory, allow_roots=()):
    if not isinstance(spec,dict) or set(spec)!={"samples","fonts"}:
        raise ValueError("Supply samples and candidate fonts.")
    if not isinstance(spec["fonts"],list) or not 2<=len(spec["fonts"])<=MAX_FONTS:
        raise ValueError("Supply 2–16 local candidate font files.")
    if any(not isinstance(p,str) or not p for p in spec["fonts"]):
        raise ValueError("Font paths must be nonempty strings.")
    fonts=[manifest_path(directory,p,allow_roots) for p in spec["fonts"]]
    if len(set(fonts))!=len(fonts) or any(not p.is_file() or p.suffix.lower() not in (".ttf",".otf") for p in fonts):
        raise ValueError("Use distinct local static TTF/OTF files.")
    rows=spec["samples"]
    if not isinstance(rows,list) or not 2<=len(rows)<=MAX_SAMPLES:
        raise ValueError("Supply 2–6 samples of one text role.")
    seen=set()
    requests=[]
    videos={}
    for s in rows:
        if (not isinstance(s,dict) or set(s)-{"id","path","frame","box","text","threshold","light","deskew"}
                or not isinstance(s.get("id"),str) or not s["id"] or s["id"] in seen
                or not isinstance(s.get("path"),str) or not s["path"]
                or not isinstance(s.get("text"),str) or not s["text"].strip()
                or len(s["text"])>64 or "\n" in s["text"]
                or not isinstance(s.get("box"),list) or len(s["box"])!=4
                or any(type(v) is not int for v in s["box"])
                or min(s["box"][:2])<0 or not 1<=s["box"][2]<=2048 or not 1<=s["box"][3]<=512
                or type(s.get("threshold",128)) is not int or not 21<=s.get("threshold",128)<=235
                or type(s.get("light",False)) is not bool
                or type(s.get("deskew",0)) not in (int,float) or not -45<=s.get("deskew",0)<=45):
            raise ValueError("Invalid sample ID, text, crop, polarity, threshold or deskew.")
        seen.add(s["id"])
        p=manifest_path(directory,s["path"],allow_roots)
        if not p.is_file():
            raise ValueError("Sample must be a local file.")
        if "frame" in s:
            if type(s["frame"]) is not int or not 0<=s["frame"]<=100000:
                raise ValueError("Use a valid decoded frame index.")
            videos.setdefault(p, set()).add(s["frame"])
        requests.append((s,p))
    decoded={p:frames(p,indices) for p,indices in videos.items()}
    loaded=[]
    for s,p in requests:
        if "frame" in s:
            image=decoded[p][s["frame"]]
        else:
            with Image.open(p) as im:
                if im.width*im.height>16000000:
                    raise ValueError("Use a local still up to 16 megapixels.")
                image=im.convert("L")
        loaded.append((s,image))
    return loaded,fonts


def review(loaded,fonts):
    accepted=[]
    rejected=[]
    for s,image in loaded:
        thresholds=(s.get("threshold",128)-20,s.get("threshold",128),s.get("threshold",128)+20)
        trials=[]
        reason=None
        # Refuse clipped/weak evidence at ANY of the contrast perturbations.
        for threshold in thresholds:
            try:
                geometry,ink=isolate(image,s["box"],threshold,s.get("light",False),s.get("deskew",0))
            except ValueError:
                reason="foreground_not_isolated"
                break
            if geometry["touches_crop"]:
                reason="ink_touches_crop"
                break
            if ink.height<12 or ink.width<4:
                reason="insufficient_ink_resolution"
                break
            trials.append((threshold,ink))
        if reason:
            rejected.append({"id":s["id"],"reason":reason})
            continue
        results=[]
        rankings=rank_many([ink for _,ink in trials],s["text"],fonts)
        for (threshold,_),ranked in zip(trials,rankings):
            results.append({"threshold":threshold,"candidates":[row for row,_ in ranked]})
        accepted.append({"id":s["id"],"text":s["text"],"trials":results,
                         "leaders":[r["candidates"][0]["font"] for r in results]})
    distinct=len({s["text"].strip().casefold() for s in accepted})
    report={"accepted_samples":accepted,"rejected_samples":rejected,
            "distinct_strings":distinct,"ranking":[],"status":"insufficient_evidence",
            "scope":"Approximate local-font mask comparison across one role; not exact identification, glyph coverage, kerning or a calibrated confidence score."}
    if not accepted:
        return report
    rows=[]
    for font in fonts:
        name=str(font)
        per_sample=[]
        for s in accepted:
            central=next(x for x in s["trials"][1]["candidates"] if x["font"]==name)
            across=[next(x for x in t["candidates"] if x["font"]==name)["distance"] for t in s["trials"]]
            per_sample.append({"id":s["id"],"median_distance":statistics.median(across),
                               "central_tracking_em":central["tracking_em"],
                               "central_width_error_px":central["width_error_px"]})
        rows.append({"font":name,"mean_sample_median_distance":statistics.mean(r["median_distance"] for r in per_sample),
                     "sample_details":per_sample})
    rows.sort(key=lambda x:x["mean_sample_median_distance"])
    report["ranking"]=rows
    winner=rows[0]["font"]
    report["leader_agreement"]=sum(x==winner for s in accepted for x in s["leaders"])/(3*len(accepted))
    report["runner_up_gap"]=rows[1]["mean_sample_median_distance"]-rows[0]["mean_sample_median_distance"]
    if distinct>=2:
        report["status"]="candidate_review_required"
    # A low gap/discordant leaders is deliberately exposed rather than turned into a guessed font.
    return report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("report",type=Path)
    p.add_argument("--allow-root",type=Path,action="append",default=[])
    a=p.parse_args()
    spec=json.loads(a.manifest.read_text(encoding="utf-8-sig"))
    samples,fonts=load_samples(spec,a.manifest.resolve().parent,a.allow_root)
    result=review(samples,fonts)
    with a.report.open("x",encoding="utf-8") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
