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

Identify audible events, attack/peak/tail, intentional silence, musical phrase and downbeat where supported. Map important cuts/reveals to the intended audio event. Preserve desired lead/lag only when suitable for target material. Do not move mandatory speech or compress reading time to hit a beat. If music differs, build a new timing grid from listened/verified anchors. Do not claim BPM based solely on an RMS peak or arbitrary intervals.

For reviewed anchors in one common clock, use an input JSON such as {"audio_ms":[400,900,1400],"visual_ms":[420,880,1420]} and:

~~~sh
python3 scripts/audio.py sync anchors.json sync-report.json
~~~

Nearest pairs and signed offsets are review aids, not automatic semantic matching. Check actual intended pairing and frame rounding. A negative offset means audio leads visual. Mark missing anchors and uncertainty. Review the final encoded file, not just the plan.

## Sound design and delivery

Choose an audible function before choosing an effect: anticipation, impact, confirmation, continuity, release, or quiet. Use user-provided or appropriately licensed assets. Avoid layering redundant sounds, masking speech, excessive loudness, or clipping. Use [finishing.md](finishing.md) and scripts/finish.py for explicit local cue mixing, gain, trim and fades. Use a capable editor for ducking and more advanced mixes; place reviewed beat-related cues with the local finishing helper when suitable. The audio.py measurement helper itself does not mix or fetch audio. Record track provenance, gain, fades, timing and intentional offsets in the target plan. Check normal-speed playback and measure actual final loudness/peak where available. If only a silent preview can be produced, label it clearly.
