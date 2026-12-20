# Measured pacing and independent review

Read [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) for upstream provenance.

## Measure

Use scan.py for full-resolution timestamp mapping and small-change cues; use pacing.py for candidate boundaries, shot statistics and pacing comparisons. Verify actual displayed video duration first (relative to the first displayed video frame, not necessarily container start or audio start). Example only: a six-second video.

~~~sh
python3 scripts/pacing.py profile 6000 ref-candidates.json --video reference.mp4 --threshold 0.30
~~~

Review each candidate at source resolution, before/after. A flash, camera whip or overlay can trigger a candidate; a subtle cut or dissolve may be missed. Try a different threshold if needed and report it. Inspect in-shot changes independently using scan.py. Never assume that candidates are cuts or that one sample per shot captures the full edit. Separate confirmed cuts from transition ranges; document ambiguous boundaries. Write a private JSON array of reviewed cut times in seconds (e.g. [1.2, 4.0]), then:

~~~sh
python3 scripts/pacing.py profile 6000 ref-reviewed.json --reviewed-cuts cuts.json
python3 scripts/pacing.py profile 12000 target-reviewed.json --reviewed-cuts target-cuts.json
python3 scripts/pacing.py compare ref-reviewed.json target-reviewed.json comparison.json
~~~

Use measured pacing and normalized bins to identify opening bursts, longer holds, and cadence changes. A lower cut rate may be appropriate when the target needs longer reading time. Compare only equivalent evidence types and detector thresholds. The helper does not measure music beats, optical flow, loudness, or visual similarity; do not imply it does. Preserve original timestamps and account for video/audio origin differences when aligning cues. Review actual video duration and boundaries if the tool rejects a candidate outside the declared duration.

## Independent visual pacing for speech, lyrics and dense audio

Do not use one scene per spoken phrase, subtitle, lyric, beat or sound cue as a default. Audio synchronization does not require a shot change. Plan independently timed tracks on the same verified clock: selected audio and semantic/prosodic anchors; text cue groups and readable intervals; visual scenes/subject and composition holds; camera/focal path; local asset entrances, exits and secondary motion; accents/SFX. Their boundaries may coincide when motivated, but none automatically inherits all boundaries of another. Audio segmentation is a planning aid, not permission to cut, reorder, speed up or replace a required source track. Preserve speech meaning, word order and intended source timing.

1. Listen to meaning, phrasing, pauses and emphasis; mark actual cue times and unknowns. Group visual beats by meaning, emotional development, visual information and reference rhythm, independently of text groups. A single persistent scene may carry several text cues, and a readable cue may span a motivated cut. Use no artificial scene quota or universal hold duration.
2. Estimate how long the viewer needs to recognize each new subject, orient in the composition and read the intended text at delivery size. Budget useful visibility, not merely layer lifetime: entrance, travel, occlusion, low opacity, blur and exit may consume readable time. Account for simultaneous demands. Compare to the actual reference and brief, not a fixed words-per-minute or cuts-per-minute target. When speech is dense, first reduce unnecessary visual novelty and competing motion, not the audio or required words.
3. When a segment is crowded, consider in order of suitability: preserve a stable scene with changing text; retain an anchor subject with subtle local motion; reframe or shift focus within a shared world; group related ideas into a longer visual beat; use a motivated shot change. Compare a simpler option against camera movement where appropriate. A rapid-cut aesthetic, actual semantic change or stale visual hold may justify more shots. Do not turn every text cue into a camera move either.
4. Keep active text synchronized to the actual audio, with readable stable layout or carefully paced word/phrase reveal. If a full phrase cannot be read in its allotted time, reduce decorative animation and competing imagery, adjust layout, use a justified phrase grouping with correct spoken order and meaningful timing, or state the constraint if mandatory copy still cannot fit. Do not silently drop words, invent speech, move active cues to fit a shot, or obscure currently spoken content. Preserve deliberate stylistic lag/anticipation only when consistent with the brief and actual comprehension.
5. Preflight the fastest speech or lyric passage, an ordinary passage and a longer quiet hold when present. Inspect the actual encoded sequence at normal speed with audio, then compare silent playback for visual overload and audio-only for timing. Distinguish actual cuts, new visual subjects, camera reframes, text changes and asset swaps. Review their clustering, subject recognition time, text visibility, attention changes and semantic transitions; a low cut count alone does not establish calm pacing. If the viewer cannot follow both text and imagery, revise the least disruptive track first and verify neighboring cues. Report what was actually inspected; do not invent perception measurements or audience reactions.

Fictional planning example (not a prescribed duration, measured reference or renderer schema): an eight-second clip with six speech/text cues at 0–1.1, 1.1–2.2, 2.2–3.4, 3.4–4.3, 4.3–6.0 and 6.0–8.0 seconds could use two related visual scenes at 0–4.3 and 4.3–8.0 seconds. Keep the first subject recognizable across the first four cues; the third cue may reframe or simply change text. Change scene at 4.3 only if the meaning, reference and attention flow justify it. Other valid plans could use one scene or several deliberate cuts. Track actual audio, text, camera and layer timing separately. This illustrates many-to-one cue mapping, not automatic segmentation or a command input.

## Review separate from production

Inspired by ReelMimic's independent reviewer pattern. When a separate reviewer agent is available, give it the target brief, selected reference traits, acceptance criteria and actual encoded output with access to reference evidence. Ask it to inspect before seeing the producer's self-assessment; never share private media with a remote reviewer without consent. Otherwise perform a clearly labelled same-agent second pass, not an independent review.

1. Audit the reference evidence: check claims against their actual timestamps, tag unsupported observations and fix the profile before reuse.
2. Check the target brief and hard constraints first, then selected style traits, timing, readability, asset fit, motion and audio. Compare actual frames at corresponding phases; compare the pacing reports where meaningful.
3. For each issue, record ID, time/region, expected vs observed behavior, severity, evidence, and a minimal actionable fix. Do not reject intentional adaptations merely for differing from the reference.
4. After revision, preserve before/after evidence at matching target moments, check the fix and adjacent frames and ensure no regression. Do not mark a fix verified based on a plan or code alone. Close it only after inspecting the new output.
5. Stop when requirements pass or the remaining issues are explicitly blocked by available tools, evidence, budget, or the brief. Report verified vs unverified and intentional changes. No invented reviewer or blanket similarity percentage.
