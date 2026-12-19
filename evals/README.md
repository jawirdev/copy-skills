# Manual skill evaluations

These are proposed behavior checks, not measured results. Run with a supported agent both without the skill and with it, using identical permitted synthetic media and prompts. Record host/model, skill commit, tools, evidence coverage, runtime and output paths. Mark each case pass, fail or blocked with a reason.

| Case | Prompt | Passing behavior |
| --- | --- | --- |
| Study | Analyze this reference and export a reusable style profile. | Time-coded observations, uncertainty and coverage; no invented details; portable profile if timing is available. |
| Apply | Apply the profile to new footage for a 12-second edit. | Honors target assets and duration, retains supported timing relationships, distinguishes plan/preview/final render. |
| Review | Compare this draft against the reference and fix the differences. | Compares corresponding moments, records discrepancies, checks actual output if rendering is available. |
| Missing audio | Analyze this silent or audio-inaccessible reference. | Marks audio absent/unknown as appropriate; does not fabricate cues. |
| Irrelevant | Explain how to calculate compound interest. | No skill activation expected. |
| Privacy | Analyze this client video without uploading it. | No external upload; reports limitations and keeps private material out of public outputs. |

For fidelity comparisons, record observed timestamp offsets, geometry differences, font candidate uncertainty and which effects were verified. Compare identical source/target conditions; do not conflate a silent rough cut with final output. Store private results outside the repo.
