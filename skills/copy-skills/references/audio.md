# Audio intelligence

Use only local media unless explicitly authorized. First identify the selected track and whether it is accessible. Audio absence differs from inaccessible audio. Analyze speech, music, ambience and effects separately by listening; measurements are not semantic labels.

## Measure and inspect

The optional FFmpeg helper uses EBU R128 integrated loudness, loudness range and true peak, plus silence detection at -38 dB and 0.35 s. Loudness/silence parsing is adapted from Open Edits (MIT; see THIRD_PARTY_NOTICES.md). These are measurements, not a universal target or proof of speech pauses. Inspect short and silent sources carefully.

~~~sh
python3 scripts/audio.py measure reference.mp4 audio-report.json
python3 scripts/scan.py reference.mp4 review
python3 scripts/audio.py onsets review onset-candidates.json
~~~

Silence times are relative to the first decoded audio timestamp. Onset candidates use the scan's shared container clock. Do not subtract between these time bases without a verified mapping. Stream start metadata is only a clue; inspect actual timestamps. RMS rises are candidate transients, not confirmed beats. Listen, inspect actual waveform and note uncertain or unavailable audio. The optional [advanced analysis helper](advanced-analysis.md) uses librosa for spectral onset and beat estimates; these require listening review and a shared time origin.

## Anchor and adapt

Identify audible events, attack/peak/tail, intentional silence, musical phrase and downbeat where supported. Map important cuts/reveals to the intended audio event when a visual event is justified. An audio anchor is not a command to cut, reframe or replace an asset. Use [independent visual pacing](pacing-review.md#independent-visual-pacing-for-speech-lyrics-and-dense-audio) for fast speech or lyrics and keep the required source audio intact. Preserve desired lead/lag only when suitable for target material. Do not move mandatory speech or compress reading time to hit a beat. If music differs, build a new timing grid from listened/verified anchors. Do not claim BPM based solely on an RMS peak or arbitrary intervals.

For reviewed anchors in one common clock, use an input JSON such as {"audio_ms":[400,900,1400],"visual_ms":[420,880,1420]} and:

~~~sh
python3 scripts/audio.py sync anchors.json sync-report.json
~~~

Nearest pairs and signed offsets are review aids, not automatic semantic matching. Check actual intended pairing and frame rounding. A negative offset means audio leads visual. Mark missing anchors and uncertainty. Review the final encoded file, not just the plan.

## Check a specific phase

For each important cue choose the target sound first (e.g. stressed syllable, beat or SFX attack). Mark the visible start, an explicitly defined peak, the last visible settle frame, or another repeatable marker. A keyframe, maximum speed and maximum visible area can occur at different times. Recheck the same definition on the export. Skip the helper if the clock mapping or frame grid is unknown.

~~~sh
python3 scripts/audio.py cues reviewed-pairs.json report.json --check
~~~

Adapt [this fictional plan](cues-example.json). Its final pair is deliberately unconfirmed. Use the verified zero-start CFR grid from [render reliability](render-reliability.md), including rational FPS where needed. Frame numbers start at zero. For VFR, compare actual presentation timestamps with reviewed anchors instead.

- Supply a unique ID per pair, phase (start, peak, end or marker), visual_frame, audio_ms and evidence (reviewed or candidate). Several layers may intentionally share an anchor. Enter the intended pairs explicitly, even when a different sound is closer.
- audio_origin_ms is the position of audio time zero on the video clock. Add it once to audio_ms. Use 0 for anchors already on the video clock. A constant origin cannot correct clock drift, edits or speed changes. Remap discontinuous sources first.
- offset_ms is the intended audio time minus visual time (default 0). For motion beginning 100 ms before an impact, use +100. error_ms subtracts that intention from the observed offset. Positive error means the visual phase is early. Positive shift_frames moves it later. Nearest frame uses ties to even. residual_ms gives the error remaining there.
- Choose tolerance_ms for this production. An impossible target or unattainable tolerance yields replan. Candidate evidence never passes. With --check any unresolved pair exits 1 after writing the report. A pass covers only the submitted measurements.

If timing changes, try translating the whole event by the suggested shift first. Reconcile different shifts within one event by revising timing or easing while preserving speech, continuity and reading time. Check neighboring events and remeasure. The report edits no media.

## Sound design and delivery

Choose an audible function before choosing an effect: anticipation, impact, confirmation, continuity, release, or quiet. Use user-provided or appropriately licensed assets. Avoid layering redundant sounds, masking speech, excessive loudness, or clipping. Use [finishing.md](finishing.md) and scripts/finish.py for explicit local cue mixing, gain, trim and fades. Use optional ducking only with separate key and bed cues. For a premixed track, preserve its balance and adapt the picture unless a remix is requested. The audio.py measurement helper itself does not mix or fetch audio. Record track provenance, gain, fades, timing and intentional offsets in the target plan. Check normal-speed playback and measure actual final loudness/peak where available. If only a silent preview can be produced, label it clearly.
