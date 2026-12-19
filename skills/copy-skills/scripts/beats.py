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


def analyze(samples):
    import librosa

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
              "status": "insufficient_evidence", "tempo_bpm_estimate": None,
              "beat_candidates_ms": [], "onset_candidates_ms": [],
              "beat_near_onset_fraction": None, "alternative_tempo_bpm": [],
              "warning": "Estimated beats and spectral onsets require listening review; "
                         "not downbeats, isolated instruments, or verified A/V alignment."}
    if len(y) < 2 * SR or np.max(np.abs(y)) < 1e-5:
        return report
    env = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP)
    if not np.any(env > 0):
        return report
    onset = librosa.onset.onset_detect(onset_envelope=env, sr=SR,
                                        hop_length=HOP, units="frames")
    tempo, beats = librosa.beat.beat_track(onset_envelope=env, sr=SR,
                                           hop_length=HOP, trim=True, units="frames")
    def times(frames):
        return [round(float(f) * HOP * 1000 / SR, 3) for f in frames
                if 0 <= f * HOP < len(y)]
    b, o = times(beats), times(onset)
    report["onset_candidates_ms"] = o
    report["beat_candidates_ms"] = b
    t = float(np.asarray(tempo).reshape(-1)[0])
    if len(b) < 4 or not math.isfinite(t) or t <= 0 or not o:
        return report
    from bisect import bisect_left
    near = 0
    for beat in b:
        i = bisect_left(o, beat)
        if any(abs(beat - x) <= 80 for x in o[max(0, i-1):i+1]):
            near += 1
    fraction = near / len(b)
    report["beat_near_onset_fraction"] = round(fraction, 3)
    if fraction < .5:
        return report
    report.update(status="estimated_review_required", tempo_bpm_estimate=round(t, 3),
                  alternative_tempo_bpm=[round(x, 3) for x in (t/2, t*2)
                                         if 30 <= x <= 300])
    return report


def analyze_file(source):
    source = Path(source).resolve(strict=True)
    if not source.is_file():
        raise ValueError("Provide a regular local media file.")
    data = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "a:0",
        "-show_entries", "stream=index,start_time:format=start_time", "-of", "json",
        str(source)]))
    if not data.get("streams"):
        return {"status": "audio_absent", "tempo_bpm_estimate": None,
                "beat_candidates_ms": [], "onset_candidates_ms": []}
    raw = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file",
        "-i", str(source), "-map", "0:a:0", "-vn", "-sn", "-dn",
        "-ac", "1", "-ar", str(SR), "-t", str(MAX_SECONDS+1),
        "-c:a", "pcm_f32le", "-f", "f32le", "-"])
    report = analyze(np.frombuffer(raw, dtype="<f4"))
    report["stream_index"] = data["streams"][0]["index"]
    report["stream_start_metadata_s"] = data["streams"][0].get("start_time")
    report["container_start_metadata_s"] = data.get("format", {}).get("start_time")
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    result = analyze_file(a.source)
    with a.output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
