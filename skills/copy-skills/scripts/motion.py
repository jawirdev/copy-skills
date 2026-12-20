"""Measure local feature motion across reviewed, timestamped frame pairs.

OpenCV Shi-Tomasi features, forward/backward Lucas-Kanade and robust
partial-affine fitting. No identity tracking, interpolation or 3D recovery.
"""
import argparse
from media_contract import manifest_path
import json
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

MAX_PIXELS = 16_000_000
MAX_FRAMES = 241


def gray(path):
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ValueError("Provide a regular local frame.")
    with Image.open(path) as im:
        if im.width * im.height > MAX_PIXELS:
            raise ValueError("Frame too large; use equally scaled frames and record scale.")
        return np.asarray(im.convert("L"))


def estimate(a, b, delta_ms, box=None):
    if (a.ndim != 2 or a.shape != b.shape or a.dtype != np.uint8 or b.dtype != np.uint8
            or a.size > MAX_PIXELS or min(a.shape) < 24):
        raise ValueError("Use equally sized uint8 grayscale frames of at least 24 pixels per side.")
    if type(delta_ms) not in (int, float) or not math.isfinite(delta_ms) or delta_ms <= 0:
        raise ValueError("Provide a positive finite interval from actual timestamps.")
    h, w = a.shape
    if box is None:
        box = [0, 0, w, h]
    if (not isinstance(box, list) or len(box) != 4 or any(type(n) is not int for n in box)):
        raise ValueError("Box must be [x,y,width,height] in first-frame pixels.")
    x, y, bw, bh = box
    if min(x, y) < 0 or min(bw, bh) < 16 or x+bw > w or y+bh > h:
        raise ValueError("Box outside frame or too small.")
    result = {"status": "insufficient_evidence", "box": box, "frame_size": [w, h],
              "interval_ms": delta_ms, "features": 0, "consistent_tracks": 0,
              "inliers": 0, "inlier_fraction": None, "transform": None,
              "warning": "Local apparent image motion only; verify correspondence and cuts visually. "
                         "Not subject identity, camera motion, physical speed or original keyframes."}
    mask = np.zeros_like(a)
    mask[y:y+bh, x:x+bw] = 255
    p = cv2.goodFeaturesToTrack(a, maxCorners=300, qualityLevel=.01, minDistance=5,
                                mask=mask, blockSize=5)
    if p is None:
        return result
    result["features"] = len(p)
    if len(p) < 8:
        return result
    q, good, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None, winSize=(21, 21), maxLevel=3)
    if q is None or good is None:
        return result
    p0, q0 = p.reshape(-1, 2), q.reshape(-1, 2)
    valid = (good.ravel() == 1) & np.isfinite(q0).all(axis=1)
    valid &= (q0[:, 0] >= 0) & (q0[:, 0] < w) & (q0[:, 1] >= 0) & (q0[:, 1] < h)
    p0, q0 = p0[valid], q0[valid]
    if len(p0) < 8:
        return result
    back, good_back, _ = cv2.calcOpticalFlowPyrLK(b, a, q0.reshape(-1, 1, 2), None,
                                                 winSize=(21, 21), maxLevel=3)
    if back is None or good_back is None:
        return result
    distance = np.linalg.norm(back.reshape(-1, 2) - p0, axis=1)
    valid = (good_back.ravel() == 1) & np.isfinite(distance) & (distance <= 1.0)
    p0, q0 = p0[valid], q0[valid]
    result["consistent_tracks"] = len(p0)
    if len(p0) < 8 or len(p0) / len(p) < .35:
        return result
    matrix, inlier = cv2.estimateAffinePartial2D(p0, q0, method=cv2.RANSAC,
                                               ransacReprojThreshold=2.0,
                                               maxIters=2000, confidence=.99, refineIters=10)
    if matrix is None or inlier is None or not np.isfinite(matrix).all():
        return result
    keep = inlier.ravel().astype(bool)
    count = int(keep.sum())
    fraction = count / len(p0)
    result.update(inliers=count, inlier_fraction=round(fraction, 3))
    if count < 8 or fraction < .6:
        return result
    points = p0[keep]
    span = np.ptp(points, axis=0)
    if span[0] < bw*.15 or span[1] < bh*.15:
        return result
    # Report displacement at the ROI center, not raw affine translation.
    center = np.array([x+bw/2, y+bh/2])
    shift = matrix[:, :2] @ center + matrix[:, 2] - center
    residual = np.linalg.norm(points @ matrix[:, :2].T + matrix[:, 2] - q0[keep], axis=1)
    scale = math.hypot(matrix[0, 0], matrix[1, 0])
    angle = math.degrees(math.atan2(matrix[1, 0], matrix[0, 0]))
    result.update(status="estimated_review_required", transform={
        "center_dx_px": round(float(shift[0]), 3),
        "center_dy_px": round(float(shift[1]), 3),
        "dx_fraction_width": round(float(shift[0]/w), 6),
        "dy_fraction_height": round(float(shift[1]/h), 6),
        "apparent_speed_px_per_s": round(float(np.linalg.norm(shift)*1000/delta_ms), 3),
        "scale_ratio": round(scale, 6),
        "rotation_clockwise_deg": round(angle, 3),
        "median_fit_residual_px": round(float(np.median(residual)), 3)})
    return result


def sequence(spec, directory, allow_roots=()):
    if not isinstance(spec, dict) or set(spec) != {"frames"}:
        raise ValueError("Supply a frames manifest.")
    frames = spec["frames"]
    if not isinstance(frames, list) or not 2 <= len(frames) <= MAX_FRAMES:
        raise ValueError("Supply 2–241 ordered frames.")
    last = None
    for frame in frames:
        if (not isinstance(frame, dict) or set(frame) - {"path", "time_ms", "box", "break_before"}
                or not isinstance(frame.get("path"), str) or not frame["path"]
                or type(frame.get("time_ms")) not in (int, float)
                or not math.isfinite(frame["time_ms"])
                or type(frame.get("break_before", False)) is not bool
                or (last is not None and frame["time_ms"] <= last)):
            raise ValueError("Use local paths and strictly increasing verified timestamps.")
        last = frame["time_ms"]
    result = []
    paths = [manifest_path(directory, f["path"], allow_roots) for f in frames]
    first = gray(paths[0])
    for a, b, path in zip(frames, frames[1:], paths[1:]):
        second = gray(path)
        if b.get("break_before", False):
            reading = {"status": "skipped_boundary", "transform": None}
        else:
            reading = estimate(first, second, b["time_ms"]-a["time_ms"], a.get("box"))
        result.append(dict(reading, start_ms=a["time_ms"], end_ms=b["time_ms"]))
        first = second
    return {"method": "OpenCV sparse LK + partial-affine RANSAC",
            "opencv_version": cv2.__version__, "pairs": result,
            "scope": "Explicit adjacent frame pairs only; no automatic ROI propagation or cut detection."}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--allow-root", type=Path, action="append", default=[])
    a = p.parse_args()
    spec = json.loads(a.manifest.read_text(encoding="utf-8-sig"))
    result = sequence(spec, a.manifest.resolve().parent, a.allow_root)
    with a.output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
