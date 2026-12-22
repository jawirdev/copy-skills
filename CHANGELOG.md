# Changelog

## Unreleased

- Development 0.16.5 fixes incomplete prerequisite reporting in `doctor.py`: local font comparison, reviewed versus decoded pacing, audio measurement versus existing-evidence checks, and planning helpers are now listed separately. Existing keys remain compatible; no renderer, dependency or profile-schema changes. Adds regression tests for missing tools and still-only review. Also adds adaptive font discovery guidance: open-ended source research, per-face license/provenance checks, visual comparison, privacy-aware acquisition, and explicit fallback when a suitable face cannot be found. No bundled font collection, downloader or network dependency. Existing security, distribution and independent blind-test holds remain.

- Development 0.16.4 separates visual scene, audio, text, camera and asset timelines for adaptive pacing. Preserve source audio and required text, budget useful readable/recognizable holds, prefer a stable scene or motivated reframing when rapid cue-driven swaps overload the viewer, and retain intentional fast cuts where appropriate. Adds a fictional many-to-one cue example and planned comparative review. No runtime, dependency or profile-schema changes. User-reported feedback motivates this guidance; effectiveness remains unverified and existing release/distribution holds remain.

- Development 0.16.3 extends adaptive motion guidance with optional shared-world compositions, camera/null-equivalent transforms, coordinated pan/zoom, lyric readability during fast phrases and preflight comparison against cuts. Add an open-ended editing vocabulary covering basic transforms, multi-axis and 2.5D/3D camera options, layer entrances/holds/exits, shot transitions, typography, timing and sound; keep existing executable cards unchanged and choose techniques by style and function. No runtime renderer or dependency changes. User-reported feedback motivates the change; actual motion improvement remains unverified. Previous security/distribution and blind-test hold remains.

- Development 0.16.2 adds optional, revision-linked visual companion guidance and an open-ended, brief-driven asset review workflow. No new runtime dependencies or renderer changes. The 0.16.1 security and blind-test hold remains in force; [visual evaluation](evals/visual-companions.md) is planned, not measured.

- Development 0.16.1 keeps the freeze. Reject incomplete scan evidence, restrict manifest-selected paths, detect changes during verification, bound stalled subprocesses and recognize numeric release candidates offline. Use Python 3.11+ for media, Pillow 13+ and the updated dependency files. Keep profile v1. See [audit, migration and residual risks](evals/technical-security.md).

- Development 0.16.0 begins feature freeze. Route instructions by deliverable, separate evidence from permissions and share media limits across preview, verification and finishing. Stage previews before no-overwrite publication, bound detailed probes, reject ambiguous profiles and bindings, and refuse manifest redirects. Profile v1 and CLI names remain. Read [migration limits and test evidence](evals/architecture.md) before upgrading and use the [release checklist](evals/release-checklist.md).

- Development 0.15.0 improves offline routing, reports missing prerequisites by task and accepts UTF-8 BOM in local plans. Silent previews preserve single-frame cuts and accept fractional FPS. Ducking aligns sidechain blocks and exposes premature compressor EOF to verification. Add isolated Windows/macOS planning checks and [compatibility evidence](evals/compatibility.md). No new runtime dependency or profile migration.

- Development 0.14.0 reduces repeated layer work, bounds effect buffers, batches typography review and shares identical PCM slices within a mix. Combine full decoding with metering and optional video hashing. Add a layer pipe watchdog, shorter instructions and [reproducible measurements](evals/performance.md). No new runtime dependencies or persistent media cache.

- Development 0.13.0 adds opt-in local rhythm and dynamics estimates, explicit phase and offset checks against target frames, and sidechain ducking of selected cues. Existing profiles, default beat analysis, nearest-anchor review and mixes without ducking remain supported. See [evaluation and limitations](evals/audio-sync.md).

- Address Field Test #01 visual detail: multi-sample font review, directional and explicit multi-stroke path masks, raster enlargement diagnostics and bounded linear-work graphic erosion (development 0.12.0). No new dependencies; no exact font or automatic handwriting reconstruction claims.

- Address Field Test #01 (issue #12): renderer-independent CFR MP4 and part audits, selective retry ranges, per-layer motion diagnostics and numerical easing/FPS comparisons (development 0.11.0). No automatic rendering or universal smoothness thresholds. Real field retest remains outstanding.

- Clarify selective multi-reference use, source roles, conflict resolution and delegated creative choices (development 0.10.1). No new tools or dependencies.

- Add opt-in local external renderer adapters, staged verified publication and synthetic engine smoke fixtures (development 0.10.0). Actual engine/host support depends on smoke results and environment; no automatic installation or cloud rendering.

- Add asset reconstruction decision rules protecting authentic media and factual content; support declarative local shapes, gradients, borders, reveal, shine, contain fit and additional easing (development 0.9.0).

- Add optional local librosa beat/onset estimates and OpenCV forward/backward feature motion with robust regional similarity transforms, reviewed time bases and synthetic regression tests (development 0.8.0). No new mandatory runtime dependency.

- Add local audio finishing with explicit cue trims, gain, fades, sample delays, limiting and encoded technical checks; preserve original video frames and require explicit existing-audio replacement (development 0.7.0).

- Add nonblocking, project-scoped version awareness and an optional read-only update checker; introduce development version 0.6.0 (not a stable release).

- Add link/ZIP quick start, session-vs-install distinction, minimal-input routing and a local capability inventory.
- Make clean-session, evidence-first generalization explicit, with genre-diverse evaluation and a blind-holdout protocol (not executed).

- Add local EBU R128 loudness, silence, RMS rise candidates and reviewed-anchor sync; credit Open Edits.
- Add seven original adaptable technique cards and validation tests; introduce a real-world benchmark protocol (not measured results).

- Reuse MIT-licensed Open Edits and REAV pacing code with attribution and local-only, validated candidate/reviewed comparisons.
- Add evidence-based separate-review workflow inspired by ReelMimic, with before/after verification.

- Make adaptive style transfer the default, with faithful and creative options and explicit constraint priorities.
- Add intent-based technique selection, adaptation decisions and target-aware review.
- Add a minimum-hold timeline helper and regression tests; keep v1 style profiles and retiming behavior compatible.

- Align skill metadata, portable licensing and dependency documentation with the Agent Skills format.
- Add CLI installation instructions, English-first documentation and retain the Indonesian guide.
- Add repository contract checks, CI and manual evaluation scenarios.
- Preserve existing media processing APIs and editing workflow.

## Initial implementation — 2026-12-19

- Reference analysis, style profiles, timing adaptation and silent rough-cut previews.
- Geometry measurement, local font matching and keyframed 2D layer rendering.
