# Evidence and inspection

## Read the scan

~~~sh
python3 scripts/scan.py reference.mp4 review-v01
~~~

Use a fresh private directory. Discard incomplete results on any error or missing, invalid or inconsistent scan.json. Only use tables after the process succeeds.

- Use scan.json as the completion marker. Check selected track indices, duration, rotation, display aspect, frame count, sampling rate and channel layout. The helper reads the first non-cover video and first audio stream. Check other tracks separately if relevant. An absent audio.csv means no audio stream was selected. An empty audio table means no windows were decoded.
- Use frame zero as the first displayed frame. Use presentation timestamps for variable frame rates. time_ms uses the same container start for both tracks. If missing, check pts_us and establish a shared origin before reporting offsets. Do not zero each stream separately. Timestamp units do not guarantee equivalent accuracy.
- Read frames.csv as differences between successive 160×90 YUV thumbnails. Inspect both high and low changes. Flashes, cuts, pans and exposure shifts can all spike. Tiny text can vanish at this resolution. Use the original for typography, color and position.
- Read audio.csv as peak and RMS levels across channels in successive 10 ms windows after resampling. The last window can be shorter. These are approximate review cues. Inspect the waveform and listen before identifying a beat, click or other sound. Do not infer perceived loudness or stereo placement from these columns.
- For example, to inspect frames 20 through 30 inclusive on video stream index 0, run this command in a new work folder with the correct source path and stream index. Number output from 20. Compare timestamps to the table.

~~~sh
ffmpeg -nostdin -n -protocol_whitelist file -i reference.mp4 -map 0:0 -vf "select='between(n,20,30)'" -fps_mode passthrough -start_number 20 frame-%06d.png
~~~

## Record what changes

Build the base timeline as consecutive start-inclusive, end-exclusive ranges. Assign V01/S01 to the first video and shot. Link overlays T01, motion M01, transition X01 and audio A01 by ID and give each its own range. Merge unchanged spans. Expand every distinct frame of fast events. For long clips, process contiguous chunks with boundary overlap, deduplicate by timestamp and report the last covered time.

| Track | Record for each meaningful change |
| --- | --- |
| Scene | Action, gesture, gaze, background and edges, viewpoint, lens impression, camera versus object movement, depth, lighting, textures, focus and attention order. For UI, follow the pointer, trigger, delay and response. |
| Layout | Center x/y and visible width/height as percentages from top left, margins, grid, layers, negative space and occlusion. Sample colors in representative source regions with time, location and color space if known. Flag compression, overlays and player chrome. |
| Type | Log all readable labels, small print, numbers, capitalization, punctuation and line breaks in a private transcript. Verify OCR. Mark obscured glyphs. Log appearance, fully readable interval, exit, weight, glyph clues, tracking, line spacing, alignment, shadow and per-letter or word staggering. Separate visible cap height from font settings. |
| Motion | Track position, pivot, scale, rotation, blur, opacity and masks at actual samples near 0/25/50/75/100% plus extrema. Describe velocity, anticipation, overshoot, settling and stagger. Infer easing from measurements. Do not claim original keyframes. |
| Cuts | Note last stable outgoing frame, first change, overlap or hidden cut, first stable incoming frame, continuity, holds, speed changes, shot duration distribution, visual match and loop seam. |
| Audio | Transcribe intelligible speech with pauses and emphasis. Map music, beat intervals, varying tempo, ambience, silence, effects, attack, peak, tail, pitch, panning, ducking and sounds crossing cuts. Separate heard layers from isolated stems. |
| Sync | Pair comparable anchors. Compute audio time minus visual time. Negative means sound leads. Name both anchors, uncertainty and unpaired events. If uncertainty exceeds the difference, leave the order unresolved. |

Report methods and units for measurements, alternatives for font or software guesses, and the observable reason for each interpretation. Include unresolved details, contradictory observations and review gaps. Check all IDs and ensure shot durations cover the entire known base timeline exactly once.

## Extract intent, not presets

For each important repeated or explicitly requested technique, record the observable pattern, likely function (e.g. direct attention, establish continuity, convey energy), evidence and confidence. Distinguish signature traits, flexible choices and incidental content. A possible alternative is a target design hypothesis, not a claim about how the reference was produced. Note dependencies such as subject motion, camera, audio beats, text length, aspect ratio and available layers. Do not infer creator intent as fact.

## Quantify pacing

Use [pacing-review.md](pacing-review.md) for a second, scene-based candidate detector and reviewed cut statistics. Distinguish shot changes from in-shot visual activity. Compare pacing at equivalent evidence levels and preserve timestamps; do not label every high-change frame a cut.

## Unfamiliar material

Use [generalization.md](generalization.md) for footage outside the examples, mixed formats and previously unseen effects. Identify active tracks and evidence before naming a style. Check what remains unchanged, not only what moves. Do not default to fast cuts, overlays, brand colors, transitions or music simply because earlier projects used them.

## Optional advanced measurements

Use [advanced-analysis.md](advanced-analysis.md) for regional apparent motion, scale/rotation estimates and spectral beat candidates. Review correspondence and timestamps; do not infer camera motion, playback speed or confirmed musical beats solely from the estimates.
