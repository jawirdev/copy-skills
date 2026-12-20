"""Estimate musical beat/onset candidates with librosa, not confirmed cues.

All audio is decoded locally by FFmpeg. No models or media are downloaded.
"""
import argparse
import json
import math
from pathlib import Path
import subprocess

import numpy as np

SR = 22050
HOP = 256
MAX_SECONDS = 300


def _track(env, start, end, sample_count):
    """Track one interval of a shared spectral envelope on the original sample clock."""
    from bisect import bisect_left
    import librosa

    report = {"status": "insufficient_evidence", "tempo_bpm_estimate": None,
              "beat_candidates_ms": [], "onset_candidates_ms": [],
              "beat_near_onset_fraction": None, "alternative_tempo_bpm": []}
    section = env[start:end]
    if not np.any(section > 0):
        return report
    onset = librosa.onset.onset_detect(onset_envelope=section, sr=SR,
                                        hop_length=HOP, units="frames")
    tempo, beats = librosa.beat.beat_track(onset_envelope=section, sr=SR,
                                           hop_length=HOP, trim=True, units="frames")

    def times(frames):
        return [round(float(start + f) * HOP * 1000 / SR, 3) for f in frames
                if 0 <= (start + f) * HOP < sample_count]

    b, o = times(beats), times(onset)
    report["onset_candidates_ms"] = o
    report["beat_candidates_ms"] = b
    t = float(np.asarray(tempo).reshape(-1)[0])
    if len(b) < 4 or not math.isfinite(t) or t <= 0 or not o:
        return report
    near = 0
    for beat in b:
        i = bisect_left(o, beat)
        if any(abs(beat - x) <= 80 for x in o[max(0, i-1):i+1]):
            near += 1
    fraction = near / len(b)
    report["beat_near_onset_fraction"] = round(fraction, 3)
    if fraction >= .5:
        report.update(status="estimated_review_required", tempo_bpm_estimate=round(t, 3),
                      alternative_tempo_bpm=[round(x, 3) for x in (t/2, t*2)
                                             if 30 <= x <= 300])
    return report


def _windows(y, env, seconds):
    # Map absolute sample boundaries, never accumulate rounded hop counts.
    for lo in range(0, len(y), seconds * SR):
        hi = min(lo + seconds * SR, len(y))
        start, end = ((i + HOP - 1) // HOP for i in (lo, hi))
        samples = y[lo:hi]
        power = np.mean(np.square(samples, dtype=np.float64))
        usable = hi - lo >= 4 * SR and np.max(np.abs(samples)) >= 1e-5
        local = _track(env if usable else env[:0], start, end, hi)
        # Only present a local grid with support; do not bridge silent gaps.
        if local["tempo_bpm_estimate"] is None:
            local["beat_candidates_ms"] = []
        # Dense speech may put an onset near every beat. Also measure repetition
        # at the fitted period (+/- one hop), independent of peak picking.
        local["pulse_correlation"] = None
        if local["tempo_bpm_estimate"] is not None:
            x = env[start:end].astype(np.float64)
            x -= x.mean()
            energy = x @ x
            lag = round(60 * SR / (HOP * local["tempo_bpm_estimate"]))
            if energy and 1 < lag < len(x) - 1:
                local["pulse_correlation"] = round(max(
                    float(x[i:] @ x[:-i] / energy) for i in range(lag-1, lag+2)), 4)
        local.update(start_ms=round(lo * 1000 / SR, 3), end_ms=round(hi * 1000 / SR, 3),
                     rms_dbfs=round(10 * math.log10(power), 3) if power else None)
        yield local


def analyze(samples, window_seconds=None):
    import librosa

    if window_seconds is not None and (type(window_seconds) is not int or not 4 <= window_seconds <= 30):
        raise ValueError("Use integer local windows of 4–30 seconds.")
    y = np.asarray(samples, dtype=np.float32)
    if y.ndim != 1 or not np.all(np.isfinite(y)):
        raise ValueError("Expected finite mono PCM samples.")
    if len(y) > SR * MAX_SECONDS:
        raise ValueError("Analyze reviewed sections of at most 300 seconds.")
    report = {"sample_rate": SR, "hop_samples": HOP,
              "grid_step_ms": HOP * 1000 / SR,
              "duration_ms": round(len(y) * 1000 / SR, 3),
              "time_origin": "first_decoded_audio_sample",
              "algorithm": "librosa spectral onset strength + dynamic-programming beat tracker",
              "librosa_version": librosa.__version__,
              "warning": "Estimated beats and spectral onsets require listening review; "
                         "not downbeats, isolated instruments, or verified A/V alignment."}
    env = np.empty(0)
    if len(y) >= 2 * SR and np.max(np.abs(y)) >= 1e-5:
        env = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP)
    report.update(_track(env, 0, len(env), len(y)))
    if window_seconds is not None:
        report["window_seconds"] = window_seconds
        report["window_note"] = ("Window estimates can jump between metrical levels. "
                                 "Dense onsets can hide weak pulse correlation. "
                                 "Compare by ear before changing timing.")
        report["windows"] = list(_windows(y, env, window_seconds))
        report["onset_strengths"] = [round(float(env[round(ms * SR / (1000 * HOP))]), 5)
                                     for ms in report["onset_candidates_ms"]]
    return report


def analyze_file(source, window_seconds=None):
    source = Path(source).resolve(strict=True)
    if not source.is_file():
        raise ValueError("Provide a regular local media file.")
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "a:0",
        "-show_entries", "stream=index,start_time:format=start_time", "-of", "json",
        str(source)], timeout=180))
    if not data.get("streams"):
        return {"status": "audio_absent", "tempo_bpm_estimate": None,
                "beat_candidates_ms": [], "onset_candidates_ms": []}
    raw = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file",
        "-i", str(source), "-map", "0:a:0", "-vn", "-sn", "-dn",
        "-ac", "1", "-ar", str(SR), "-t", str(MAX_SECONDS+1),
        "-c:a", "pcm_f32le", "-f", "f32le", "-"], timeout=1800)
    report = analyze(np.frombuffer(raw, dtype="<f4"), window_seconds)
    report["stream_index"] = data["streams"][0]["index"]
    report["stream_start_metadata_s"] = data["streams"][0].get("start_time")
    report["container_start_metadata_s"] = data.get("format", {}).get("start_time")
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--window-seconds", type=int, choices=range(4, 31), metavar="N",
                   help="Also estimate local tempo, accents and RMS in 4–30 second windows")
    a = p.parse_args()
    result = analyze_file(a.source, a.window_seconds)
    with a.output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
