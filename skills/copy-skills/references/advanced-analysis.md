# Optional advanced beat and motion analysis

Use the established librosa and OpenCV libraries rather than reimplement their algorithms. They are optional dependencies, not bundled code or mandatory setup. If permitted and needed, install into a project environment:

~~~sh
python3 -m pip install -r requirements-advanced.txt
~~~

The tools run locally and do not download models or media. If unavailable, continue with the basic scan, pacing, audio and manual geometry evidence. Do not infer new capabilities from the mere presence of a module.

## Spectral beat estimates

~~~sh
python3 scripts/beats.py music.wav beat-report.json
~~~

The helper decodes the first audio track to 22,050 Hz mono PCM with FFmpeg, measures spectral onset strength and uses librosa's dynamic-programming beat tracker. A 256-sample hop is about 11.6 ms; that is grid resolution, not timing accuracy. It analyzes at most 300 seconds; use explicitly reviewed sections for longer media. Silence, short samples or weak onset agreement can yield insufficient evidence. Tempo and beat times are estimates; the half/double alternatives are possible metrical interpretations, not independently detected tempos. A beat grid is not a downbeat detector, a source separator or a SFX classifier.

Listen to the actual track, check onsets, musical phrases and any tempo changes, and mark reviewed anchors separately. For variable tempo, add `--window-seconds 6` (integer 4–30). This reuses one spectral envelope. Compare adjacent nonoverlapping windows for changes in candidate spacing, tempo and mono RMS dBFS (null at zero power). Local times remain relative to the first sample of the whole input. Windows shorter than four seconds, silent windows and unsupported estimates supply no local grid. Global onset_strengths align by index with global onset_candidates_ms and indicate relative spectral changes within this recording.

Treat apparent tempo changes as listening prompts. A window can mix two tempos or select a half/double interpretation. Dense speech can inflate beat_near_onset_fraction. Compare pulse_correlation, the mean-centered onset envelope autocorrelation at the estimated period (best of ±1 hop, normalized by zero-lag energy). Near zero indicates weak repetition at that period even with many nearby attacks. This diagnostic cannot assign a source or a confidence probability. Retain silence and free timing where appropriate.

Use the actual target music, not the source grid, when adapting. Audio times are relative to the first decoded audio sample. Stream-start metadata is not proof of shared A/V timing; establish a verified mapping before syncing. Use audio.py sync for reviewed anchors and finishing.md for the actual mix. Never automatically move all cuts onto the nearest beat at the expense of narrative or reading time.

API references: https://librosa.org/doc/0.10.2/generated/librosa.beat.beat_track.html and https://librosa.org/doc/0.10.2/generated/librosa.onset.onset_detect.html

## Measure apparent motion

Extract original frames at known presentation timestamps using analysis.md. Select consecutive frames or sufficiently close samples within the same shot. Supply a private manifest (paths relative to its folder or absolute local paths), e.g.:

~~~json
{"frames":[
  {"path":"frame-00020.png","time_ms":800,"box":[30,50,160,120]},
  {"path":"frame-00021.png","time_ms":840,"box":[32,50,160,120]},
  {"path":"frame-00022.png","time_ms":880}
]}
~~~

~~~sh
python3 scripts/motion.py frames.json motion-report.json
~~~

Coordinates refer to equally sized decoded frames, with the origin at top left. A box is the area in the outgoing frame for the next pair; omit for the whole frame. Set break_before true on the incoming frame of a known cut to skip that pair. Do not use this as a cut detector. The helper tracks textured features forward and backward with pyramidal Lucas-Kanade, rejects inconsistent points and fits a partial affine model using RANSAC. Low support or poor spatial distribution yields insufficient evidence. Report estimated center displacement, frame-normalized motion, apparent speed, scale and clockwise image-coordinate rotation. Fit residual and support are diagnostics, not calibrated confidence probabilities. The method cannot determine subject identity, distinguish camera vs object movement automatically, measure 3D, recover original keyframes or render optical-flow retiming. Foreground and background should be analyzed in separate regions; parallax, deformation, blur, repetitive patterns, occlusion and cuts can invalidate the model even when a fit exists.

Use the measured trajectory to compare timing, anticipation, overshoot and settle, and to guide target keyframes only after visual review. For a new subject or framing, preserve normalized motion and function where appropriate, not raw source pixels. Compare actual rendered frames at corresponding phases. Do not fabricate tracking when evidence is insufficient. For velocity editing, distinguish apparent motion speed from the source playback-rate multiplier; a flattened reference alone cannot uniquely reveal the latter.

API reference: https://docs.opencv.org/4.x/d4/dee/tutorial_optical_flow.html
