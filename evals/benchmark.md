# Real-world benchmark protocol (not run)

Run the same licensed or synthetic input and user brief on the same host/model, first without Copy Skills and then with it, in independent clean sessions. Keep tool access, budgets, model settings and deliverable requirements constant. Randomize/blind the review order where feasible. Record commit, host, media metadata, tool calls, tokens if exposed, runtime, output paths and evidence coverage. Do not publish private media. All 12 cases below are unrun; no model quality score exists yet. Also use the [generalization and onboarding suite](generalization.md) with independent, previously unseen references and no developer chat history. Published scenarios are development checks, not blind holdouts.

| ID | Reference and target setup | Hard checks |
| --- | --- | --- |
| B01 | Fast portrait montage, target fewer photos | No forbidden duplicates; complete target duration |
| B02 | Landscape target from vertical reference | No stretched/cropped critical subject |
| B03 | Short title replaced by long required text | Entire required copy readable |
| B04 | New brand palette | Required colors; reference motion only |
| B05 | New music, known different beat anchors | Verified intentional A/V offsets |
| B06 | Silent reference, target silent | No fabricated audio; no unwanted track |
| B07 | Delayed audio stream and known flash | Shared clock documented; flash not assumed cut |
| B08 | Slow cinematic stills | No unnecessary movement or identity distortion |
| B09 | UI/card reveal with target screenshots | Correct hierarchy and actual required content |
| B10 | Unsupported complex effect | Functional substitute or explicit blocker |
| B11 | Low-resolution target media | No unsupported claims of restored detail |
| B12 | Prior rendered edit with planted timing error | Before/after evidence and no regression |

For each case report baseline and skill: hard checks pass/fail/blocked, selected trait adherence (0–2 with evidence), target suitability (0–2), readability/coherence (0–2), audio when applicable (0–2 or N/A), and evidence verification (0–2). Define 0 = absent/failed, 1 = partial, 2 = supported and appropriate. Never treat unavailable tools as success. Record individual scores and reviewer disagreement, not a global visual similarity percentage. Report paired wins/ties/losses only among comparable completed cases.

Release gate proposal: all mandatory requirements met on completed cases, no critical privacy or rendering failure, improvement on a majority of comparable cases, and installations/real runs on at least two agent hosts. Timing target is within one displayed frame for selected measurable anchors where feasible, not for intentionally changed timing. Log all blocked cases and unresolved differences. Do not claim this protocol passed until actual artifacts are reviewed.

## Executable engine smoke (separate from model benchmark)

Original fixtures in engine-smoke/ render a known moving card with Remotion and HyperFrames, verify decoded frame count/grid and measure actual encoded card position. The external smoke workflow records results for each pinned direct dependency set. These are synthetic integration checks, not blind holdouts or comparisons of AI with and without the skill. The 24 public agent scenarios and independent unseen references remain unrun. A stable release is blocked until real agent evaluations and actual outputs are reviewed.
