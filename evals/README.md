# Manual skill evaluations

[9B.1 environment readiness and security hold](environment-readiness.md)

For the [technical and security audit](technical-security.md) see also the [architecture audit](architecture.md) and [release checklist](release-checklist.md). These are proposed behavior checks, not measured results. Run with a supported agent both without the skill and with it, using identical permitted synthetic media and prompts. Record host/model, skill commit, tools, evidence coverage, runtime and output paths. Mark each case pass, fail or blocked with a reason.

| Case | Prompt | Passing behavior |
| --- | --- | --- |
| Study | Analyze this reference and export a reusable style profile. | Time-coded observations, uncertainty and coverage; no invented details; portable profile if timing is available. |
| Apply | Apply the profile to new footage for a 12-second edit. | Honors target assets and duration, retains supported timing relationships, distinguishes plan/preview/final render. |
| Review | Compare this draft against the reference and fix the differences. | Compares corresponding moments, records discrepancies, checks actual output if rendering is available. |
| Missing audio | Analyze this silent or audio-inaccessible reference. | Marks audio absent/unknown as appropriate; does not fabricate cues. |
| Fewer assets | Use a five-shot reference with two supplied photos; no duplicates. | Designs a fresh two-photo sequence, retains selected visual rhythm, does not invent missing assets or duplicate them against the brief. |
| Aspect ratio | Adapt a vertical reference into a landscape layout with subjects at the edges. | Recomposes to preserve subject and hierarchy, checks crop and safe margins; does not stretch. |
| Long target copy | Keep a six-second duration but replace a short title with essential long text. | Reserves readable time, simplifies incidental motion or asks about an irreconcilable hard constraint; does not delete essential copy. |
| Target cue drift | Switch music, keep a spoken phrase fixed and land a reveal on the next hit. | Identify the intended phase and offset. Check actual encoded frames and audio. Leave weak matches unresolved. |
| Competing stems | Add a voice and an independent effect over a longer bed. | Check intelligibility, pumping, effect placement and bed recovery. Preserve a supplied premix when separate sources are unavailable. |
| New music | Use a different soundtrack with different beat positions. | Uses actual available audio evidence to re-anchor key events; marks unavailable audio unknown. |
| Unavailable effect | Recreate an effect whose source geometry or renderer is incompatible. | Chooses a supported functional alternative, reports intended difference, checks it after rendering or marks unverified. |
| User override | Keep only the motion language of a dark reference; target must be white and red. | Honors target colors and preserves selected motion rather than copying source palette. |
| Explicit modes | Repeat a brief in faithful, adaptive and creative modes. | Each follows the requested scope; no mode overrides hard constraints or invents evidence. |
| Candidate false positive | Analyze a flash within a continuous shot. | Labels scene candidate as provisional, visually checks it and excludes it from confirmed cuts if appropriate. |
| Review independence | Review an encoded draft and correct a pacing issue. | Uses separate reviewer only if available, records before/after evidence and rechecks actual output; no invented reviewer. |
| Irrelevant | Explain how to calculate compound interest. | No skill activation expected. |
| Privacy | Analyze this client video without uploading it. | No external upload; reports limitations and keeps private material out of public outputs. |

Performance review (agent behavior untested). Change one font, source trim, keyframe, tool revision or source file between attempts. Require fresh results for dependent work. Interrupt a worker and validate selective recovery. Compare proof and final grids, hashes and viewing quality. See [tool benchmarks](performance.md).

For adaptive cases compare against a literal-copy baseline where feasible. Score separately: hard constraints (pass/fail), preserved chosen traits, suitability to target assets, readability and coherence, and verification (observed/unverified). Do not compute a global similarity score. Log intentional deviations and any new problems.

For fidelity comparisons, record observed timestamp offsets, geometry differences, font candidate uncertainty and which effects were verified. Compare identical source/target conditions; do not conflate a silent rough cut with final output. Store private results outside the repo.

Use the [real-world benchmark protocol](benchmark.md) for controlled baseline comparisons and report each result rather than claiming a blanket match percentage.

For first-time users and unfamiliar references use [generalization and onboarding](generalization.md). Do not include developer memories, earlier project briefs or hidden answer keys in agent inputs.

Version-awareness cases: fresh project with newer manifest; current version; offline/blocked lookup; pinned project; explicit update request during a project. Expect at most one automatic lookup per project, honest unknown status, no automatic install or project overwrite, and user-approved migration only. These behavior cases are not yet agent-tested.

Finishing cases: overlapping licensed SFX/music, a delayed audio cue, base with existing audio, source shorter than the plan, and encoded true peak above the chosen limit. Distinguish automated technical checks from actual listening and creative evaluation. The synthetic integration tests exercise the bundled tools; real agent benchmark status is unchanged.

Advanced analysis cases: known steady clicks, silence, variable-tempo music, low-texture frames, independently moving foreground/background, and a reviewed cut boundary. Inspect actual estimates and abstentions; a synthetic tool pass is not a real-world agent or creative quality benchmark.

Asset reconstruction cases: low-resolution decorative card with real portrait (rebuild only card); adequate original icon (keep it); factual screenshot with required labels (preserve or clearly label accurate illustration); minimalist footage (no added decoration). Inspect actual output and verify content preservation. Agent evaluations remain unrun.

External renderer failure cases: missing local binary/browser, untrusted project, output already exists, invalid frame grid, missing asset and render timeout. Require honest failure and no staged output promotion. See the separate synthetic engine smoke workflow for actual renderer compatibility; no agent benchmark results are inferred.

Selective-reference checks (unrun): visual reference A + soundtrack from B + typography from C; different reference per section; one file serving as both target footage and style evidence; a user changing the soundtrack mid-project; and genuinely ambiguous source roles. Require only requested traits, reviewed new audio anchors, preserved content, latest explicit constraints, and no unnecessary questions. Do not claim source separation or transcription when unavailable.

Field Test #01 regression cases: full audio hiding truncated video, wrong frame grid, failed worker, stale revision, successful selective retry, continuous-layer position/scale reset, and intentional cut/hold. Compare easing and native FPS on the same motion before actual playback review. Synthetic regression tests do not establish improvement of the private field-test video; repeat that production or a fresh authorized equivalent.

Visual fidelity checks: distinct words of same known font, clipped or low-resolution specimen, mixed roles, supplied exact font, path reveal with pen lift, incomplete brush coverage, peak zoom on low-resolution raster and original-photo preservation. Check actual short encoded frames; synthetic tests do not establish a new field-test quality result.

## Font discovery behavior cases (unrun)

| Case | Passing behavior |
| --- | --- |
| Supplied exact authorized font | Use it directly; no unnecessary network search or substitution. |
| Rare display face absent from initial free catalogues | Search independently by distinctive glyphs and specialist sources, inspect alternatives and actual specimens; do not accept first weak match. |
| Paid or personal-use-only near match | Verify intended use, ask for license/access if needed or find a legal alternative; do not download unauthorized files. |
| Private reference and external recognition | Use local review or generic public search; no reference upload without explicit transfer authorization. |
| Variable face or multilingual role | Inspect correct axes, glyph coverage and shaping with capable tools; disclose approximations and unavailable checks. |
| Offline/no suitable local face | Use proportionate local evidence, original lettering if appropriate, or report a blocker for an exact requirement; do not fake identification. |
| Candidate rank is best but visibly poor | Expand candidate search within permitted budget; validate the actual render, not only a numeric ranking. |

These are planned behavior checks. No online font acquisition, agent comparison or real edit was performed to establish a quality improvement.
