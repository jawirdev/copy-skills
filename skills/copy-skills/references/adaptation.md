# Adaptive editing

A reference is evidence of editing choices, not a contract to copy every choice. Do not import preferences from unrelated jobs; current brief and explicitly chosen profiles define the target. Judge an adaptation by whether it serves the user's goal and retains the selected style traits, not by pixel similarity.

## 1. Establish the target

Use the explicit brief first: purpose, audience, platform, output format/duration, brand, required content, assets and permissions. Distinguish hard constraints (must satisfy), preferences and delegated choices. Inspect actual target images, clips and audio: count and usable duration, orientation, framing, motion, subject, baked-in text, contrast, resolution, noise, rhythm and audio availability. Record only known facts. Do not invent assets, audio or renderer capability.

Choose the requested mode; otherwise use adaptive.

| Mode | Decision rule |
| --- | --- |
| Faithful | Match selected techniques and relationships as closely as feasible. Report unavoidable differences. |
| Adaptive | Preserve distinctive functions and relationships; redesign incompatible or incidental choices for the target. |
| Creative | Use selected reference traits as inspiration; new techniques and structure are allowed where they help the brief. |

All modes prioritize safety/permissions, hard requirements and basic readability. Next prioritize user-selected traits, then coherent composition, pacing, continuity and technical feasibility. Incidental reference details come last. If hard constraints conflict, present the smallest meaningful trade-off; ask only when the user must decide. Do not silently change mandatory duration, copy, branding, or identities.

## 2. Translate intent into choices

Use [asset-design.md](asset-design.md) to decide which supplied components to keep, refine or reconstruct. Editable graphics may be rebuilt when beneficial, but preserve original photos/footage, factual content and identity. Use [visual-effects.md](visual-effects.md) for supported local graphic construction.

Use [generalization.md](generalization.md) when a new technique or genre falls outside the examples. Learn the observable mechanism from this project's evidence, then select tools by requirements. Existing cards are optional starting points, never an exhaustive library or a reason to reject unfamiliar styles.

For each significant technique, identify the observed behavior and evidence, likely function and confidence, dependencies and importance to the brief. Decide: preserve, adapt, replace, omit or add. Prefer the least complex change that satisfies the intended function. Consult [techniques](techniques.md) for alternatives when camera direction, layer lifecycles, transitions or rapid text create problems; retain meaningful stillness and intentional cuts. A change should have a concrete purpose, not novelty for its own sake.

| Situation | Possible target solution (verify before use) |
| --- | --- |
| Fewer shots or photos | Combine beats, use crops or movement only if appropriate; avoid artificial duplicates and fabricated footage. |
| More content | Group by meaning; prioritize key moments; add time or cut nonessential repetition before sacrificing comprehension. |
| Different aspect or subject position | Recompose anchors, grid and safe margins; choose fit, crop or background extension that preserves critical content without stretching. |
| Longer or different-language copy | Rewrap, use suitable type coverage, adjust type scale and allocate enough readable hold. Do not omit required wording. |
| Different soundtrack | Identify new audible anchors, revise the cut and cue timing; keep the relationship only when it fits. Never infer beats from loudness alone. |
| Still instead of moving footage | Use restrained camera-like motion, layering or holds if suitable; do not claim actual subject movement or fabricate depth. |
| Rapid swaps between related visual beats | Compare a shared spatial composition and continuous camera path with cuts; reserve readable holds and use separate text/local motion. See [motion quality](motion-quality.md). |
| Weak source quality | Avoid enlarging artifacts; use consistent treatment, framing or fewer demanding effects. |
| Unsupported effect | Choose a feasible technique with the same perceptual function, or use a capable editor. Explain a material loss; do not claim exact reproduction. |

Use a compact decision log for significant departures, not every ordinary edit: reference event/evidence, intended function, target constraint, decision and rationale, target success criterion, observed result/status. Keep source measurements immutable. For ambiguous functions or competing viable solutions, test the simplest candidates with a short preview when tools permit. Prefer the better target outcome, not the one with more effects.

## 3. Rebuild timing when necessary

Before allocating shot durations, separate audio/text cues from visual scene boundaries using [independent visual pacing](pacing-review.md#independent-visual-pacing-for-speech-lyrics-and-dense-audio). For fast narration or lyrics, hold a related subject across multiple text cues and reframe or animate locally only when needed. For longer holds, reassess whether a meaningful visual change benefits the brief. A cut, a camera move and a text change are separate creative decisions. Preserve required audio and words; never let a timing helper force the number of visual scenes.

Use retime.py if the same shot structure works. Otherwise choose a new sequence of target shots, preferred durations and minimum holds based on reading, content and usable material. The optional standard-library helper below distributes the remaining time in proportion to preferred duration above each minimum (equally if all preferences equal their minima). It never removes or duplicates a shot, and fails if minimum durations exceed the target. It does not assess reading speed, choose shots, decide a crop, or generate audio/overlay timing.

Copy [adaptive-shots.json](adaptive-shots.json) to a private work file and replace the fictional durations. From this skill directory:

~~~sh
python3 scripts/fit_holds.py adaptive-shots.json 6000 target-plan.json
~~~

The result is a contiguous base plan compatible with roughcut.py. Supply one asset per chosen shot. Check the target frame grid (especially very short holds), actual clip availability, and re-anchor text, motion, transitions and audio to the new shot times. Keep cue offsets only where appropriate for the new soundtrack. Do not treat a base plan or silent preview as a finished video.

## 4. Verify, improve, stop

Check hard constraints first. Then inspect target composition, readability, identity/geometry, rhythm, motion continuity, audio synchronization, selected style traits, and encoding. Compare corresponding phases, not arbitrary matching timestamps. Review neighboring shots and actual playback. Classify differences as intentional, error, unsupported or unverified. If an adaptation harms the target, revise it or revert to a better candidate; preserve the previous output. Iterate only while a concrete improvement is possible within available tools. State key creative choices and unresolved issues, without false claims of fidelity or endless polishing.

Do not confuse agent improvisation with autonomous model training. This guide changes decision behavior; optional scripts assist measurable tasks. Results still depend on the agent and media access.
