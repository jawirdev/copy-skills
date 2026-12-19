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

## Review separate from production

Inspired by ReelMimic's independent reviewer pattern. When a separate reviewer agent is available, give it the target brief, selected reference traits, acceptance criteria and actual encoded output with access to reference evidence. Ask it to inspect before seeing the producer's self-assessment; never share private media with a remote reviewer without consent. Otherwise perform a clearly labelled same-agent second pass, not an independent review.

1. Audit the reference evidence: check claims against their actual timestamps, tag unsupported observations and fix the profile before reuse.
2. Check the target brief and hard constraints first, then selected style traits, timing, readability, asset fit, motion and audio. Compare actual frames at corresponding phases; compare the pacing reports where meaningful.
3. For each issue, record ID, time/region, expected vs observed behavior, severity, evidence, and a minimal actionable fix. Do not reject intentional adaptations merely for differing from the reference.
4. After revision, preserve before/after evidence at matching target moments, check the fix and adjacent frames and ensure no regression. Do not mark a fix verified based on a plan or code alone. Close it only after inspecting the new output.
5. Stop when requirements pass or the remaining issues are explicitly blocked by available tools, evidence, budget, or the brief. Report verified vs unverified and intentional changes. No invented reviewer or blanket similarity percentage.
