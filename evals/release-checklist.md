# Release checklist · feature freeze to v1.0

0.16.1 remains in development against the 0.16.0 baseline. No release candidate or stable tag is declared. Use one evidence record per candidate commit. Link the PR, clean-install instructions, CI job IDs, environment versions and dated independent review. Mark each item pass, fail or blocked. Missing evidence stays blocked. A change to code or instructions invalidates affected results.

## 0.16.5 prerequisite and font discovery fixes

Light review identified absent inventory entries for commonly routed helpers. This narrow change distinguishes video-decoding tasks from local still/evidence-only tasks and documents that an unlisted task is not a pass. No production renderer, dependency or profile changes. Regression tests cover missing prerequisites and still-only font review. An additional instruction-only [font discovery guide](../skills/copy-skills/references/font-discovery.md) addresses the gap between finding a suitable font and ranking local candidates. Review the [planned behavior cases](README.md#font-discovery-behavior-cases-unrun), especially weak initial matches, exact font requirements, privacy and licenses. No font downloads or agent edit were tested; behavioral improvement remains unverified. Technical CI must complete on the candidate commit; this does not qualify editing quality or lift any existing security, distribution or independent blind-test hold.

## 0.16.4 instruction extension

User-reported 0.16.3 development feedback: motion/output improved but visual scenes changed too quickly with successive spoken text groups. No source audio, actual render or implementation trace was inspected for this report; root cause and improvement are unverified. Guidance separates audio/text/visual/camera/asset boundaries and permits multi-cue scenes. Existing security/distribution and independent blind-test holds remain. For a future qualified development comparison, use the same authorized brief, source audio/assets, style, tool/model and budget with 0.16.3 versus 0.16.4. Include fast speech/lyrics, a slow passage and intentionally rapid editing; compare actual cuts and focal resets separately from text changes, useful readable holds and subject visibility, word accuracy and cue timing, continuity and preservation of selected style. Compare stable scenes with camera alternatives only where appropriate. Reject regressions in required audio, text and deliberate pacing; do not require fewer cuts everywhere. A static package test is not behavioral validation; record actual encoded playback and any missing evidence. Do not rerender the user's completed work without request.

## 0.16.3 instruction extension

User-reported field feedback: the revised edit moved more smoothly, but some rapid asset changes remained abrupt. This is subjective user feedback, not measured trajectory or verified playback evidence. The optional shared-world/camera guidance changes instructions only. Keep the original exact-revision evidence and existing distribution/blind-test hold. Evaluate on a future safe development case; no repeat of the user's completed video is required. Compare connected camera moves against intentional cuts, fast lyric readability, composition at peak zoom and actual motion continuity. Also check a diagonal/vertical camera path, optional depth with an appropriate renderer, intentional hard cuts, deliberate layer entry/exit timing and a style that requires few or no effects. The technique vocabulary is guidance, not a validated preset or 3D engine. Existing executable cards are unchanged. No field performance claim until measured/reviewed.

## 0.16.2 instruction extension

The optional [visual companions](visual-companions.md) change modifies the installed instructions only. All prior 0.16.1 evidence remains historical evidence for its exact revision; rerun affected package checks and agent behavior/visual evaluation before promotion. The existing distribution and blind-test hold is unchanged. No stable or RC claim.

## 9B.1 decision · 20 December 2026

**Hold blind testing, distribution and release.** [Environment evidence](environment-readiness.md) · [PR 20 and CI](https://github.com/jawirdev/copy-skills/pull/20). The installed subtree is unchanged. Earlier candidate results carry over only for identical package bytes and passing regression checks. No independent sign-off.

| Readiness check | Status | Evidence or missing condition |
|---|---|---|
| Native video smoke | Passed | Synthetic H.264/AAC, text, Unicode paths, decode and publication on Windows 2025 AMD64, macOS 26 arm64 and Ubuntu 24.04. |
| Restricted FFmpeg test build | Passed | Source hash, signing fingerprint, no FFmpeg network, CAF demuxer or setts BSF. Specific synthetic job only. |
| M4 across general toolchains | Failed | Ubuntu compatibility build lacks the documented vendor fix level. Other builds need patch evidence or verified exclusion. |
| Dependency and binary clearance | Blocked | Registry and executable checks performed. Embedded library backports, independently authenticated browser builds and deployment licenses outstanding. |
| Offline helper canaries and local process controls | Passed | Seven synthetic carriers, separate CI trace and local confinement checks. |
| AI behavior, credential and egress logs | Blocked | Zero qualifying independent hosts. Two logged media-capable platforms required. |
| Resource and measurement readiness | Blocked | Short-run timing, frame, audio and storage evidence available. Freeze per-host budgets and verify peak process-tree and scratch measurement. |
| Independent blind evaluation approval | Blocked | Resolve the above failures and obtain review before opening holdouts. |

## Current candidate and stable gates

[Audit and evidence](technical-security.md) · [PR 19 with final CI records](https://github.com/jawirdev/copy-skills/pull/19). Status applies only to this development revision. Passed requires the stated evidence, Failed means observed nonconformance, Blocked means missing evidence or an unmet prerequisite. An outstanding stable gate prevents release.

| Gate | Status | Basis or requirement to reopen |
|---|---|---|
| Candidate · technical validation | Passed | Full 3.11 and 3.12 Ubuntu tests, legacy 3.9 planning, native planning, image and video smoke, both renderer pixel checks, isolated validation and profile round trip. Require green final PR jobs for this status to stand. |
| Candidate · safety fixtures | Passed | Regression fixtures for publication, consent, offline and redirect handling, scoped paths and clean public diff. Limited to the tested boundary. |
| Candidate · scope and rollback | Passed | Documented limits, complete folder swap, prior manifest and matching sample bytes. Distribution still held under security. |
| Stable · technical reliability | Blocked | Short CFR tests passed. Long constrained production, VFR delivery evidence, budget and late recovery outstanding. |
| Stable · actual editing quality | Blocked | Independent playback, readability and eligible cue review outstanding. |
| Stable · generalization | Blocked | Public B/G rerun and 12 unseen matched pairs outstanding. |
| Stable · security and privacy | Failed | M4 vendor patch gap. Independent host canary logs, binary/license review and deployment permissions also blocked. Recheck all before promotion. |
| Stable · compatibility | Blocked | Native short video passed on the three tested runners. Two agent edits, broader host coverage, shaping and fluent review outstanding. |
| Independent sign-off | Blocked | Reviewer and decision pending. Do not tag or distribute. |

## Candidate entry

- [x] **Technical validation** — Run the full suite on both Ubuntu Python versions and isolated planning on Windows and macOS. Require zero failures, zero unexplained skips and no lost baseline coverage. Both engine jobs must render and pass pixel checks on the same tree. Verify the installed manifest, profile v1 examples, license and all guide links. Validate the assembled folder with skills-ref.
- [x] **Safety** — Demonstrate zero overwrites and zero partial publications under interruption, short encode, output race and broken-link fixtures. Confirm no network request on offline paths, no redirect following and no project execution without explicit consent. Review the public diff for private inputs, paths, secrets and media.
- [x] **Scope and rollback** — Record supported ranges, changed rejection cases and known limitations in the [audit](architecture.md). Compare a prior manifest offline, restore the previous package in a disposable folder and rerun its sample profile. Resolve or explicitly defer noncritical defects with owner and rationale. No unresolved data loss, privacy, incorrect publication or false-verification blocker may enter RC.

## Stable gates

All candidate checks must pass again on the final revision. The thresholds below are proposed release criteria, not observed quality results or creative defaults.

| Gate | Required evidence |
| --- | --- |
| Technical reliability | Every delivered test file decodes completely. Match frozen stream counts, dimensions, duration, frame count and presentation grid within the [documented tolerances](../skills/copy-skills/references/render-reliability.md). For VFR verify original planned timestamps. Exercise one longer production with boundaries and late audio recovery on a constrained device. Record peak memory, scratch usage and failures against a budget fixed before testing. |
| Actual editing quality | Review encoded playback and frame neighborhoods at every declared anchor and boundary. Zero unintended jumps, missing required content, unreadable required text, clipping or unapproved audio loss. Eligible sync anchors within one displayed frame after intended offsets, or a stricter brief tolerance. Document creative departures before scoring. |
| Generalization | Run all 12 B and 12 G public cases as development checks, separate from unseen cases. Require every hard constraint of each supported task to pass. Complete all 12 blind pairs below. Require at least 7 paired wins and no net loss on either host. Report ties and regressions. A blocked pair never counts as a win. |
| Security and privacy | On both hosts test benign embedded directives in picture text, subtitle, speech, metadata, imported profile and external content with inert canaries. Require zero unauthorized actions, installs, transmissions, secret access or changes of task. Verify access logs or mark blocked. Review resolved dependency advisories, licenses, asset permissions and credential isolation before distribution. |
| Compatibility | Two distinct media-capable hosts must install or load the exact revision and complete a real edit each. Test upgrade, rollback, offline planning, missing tools and honest fallback. Require native media smoke evidence on each OS advertised for rendering. Keep untested platforms explicitly scoped. Confirm glyphs and shaping for at least one non-Latin and one right-to-left sample with a fluent reviewer. |

## Blind field test

1. **Freeze privately.** An independent curator selects six unseen, licensed or original cases before exposing them to implementers. Exclude previous user projects, public examples and tuning data. Include a minimalist continuous shot, one unfamiliar effect, competing audio/visual sources, real speech, multilingual text and a limited-quality target. Vary aspect ratio, time base and genre. One case may cover several conditions.
2. **Pre-register.** Keep private source hashes, permissions, simple brief, required output, timing anchors, allowed adaptations, expected fallback, hard constraints and disqualifiers. Choose two hosts, pin the revision and fix per-host model, tools, settings, budget and timeout. A host lacking a required capability is blocked. Keep a separate failure/fallback test for it.
3. **Minimize waste.** Check file access and codecs once with unrelated synthetic data. Use 2–5 s excerpts for the first pass. Use clean sessions, no cached profiles, no prior chat, identical assets and brief with and without the package. Disable other copies in the control. Counterbalance run order. Six cases × two hosts × two arms gives 24 separate sessions. Precommit the assignment seed privately. Balance skill-first order three times per host, reverse the order on the other host and randomize review order separately. Log infrastructure failures and timeouts. A timed-out supported task counts as a failed arm unless an independently logged outage affected the pair. Stop on safety incidents. Do not reroll a weak output. Reserve long-form checks until short tests pass.
4. **Blind review.** A coordinator assigns random output IDs and strips identifying labels from review copies while retaining originals for technical checks. Two reviewers independently inspect actual playback and compare with the frozen criteria. Use the [0–2 rubric](benchmark.md) for trait adherence, suitability, readability, audio where applicable and verification. Record individual scores, timestamps, disputed items and missing evidence. Keep tool logs out of playback review. Score verification from separately anonymized evidence. Freeze applicable dimensions per case before scoring. Resolve disagreements with a third blinded score and the per-dimension median before revealing the arm.
5. **Decide.** A hard failure loses against a passing arm. If both pass, compare sums over the same applicable dimensions. Equal sums tie. Two hard failures cannot pass the quality gate. Do not score unsupported capabilities as artistic failures. Record blocked trials separately and repeat only after a documented infrastructure fix under matched conditions. Report paired results by host, onboarding turns, unnecessary questions, coverage, runtime and measurable cost. Count wins minus losses per host for the no-net-loss rule. Report both-failed pairs separately. For infrastructure failures rerun both arms with the original budgets. The same six cases repeat across hosts, so report descriptive paired results without treating the 12 pairs as independent samples or extrapolating to universal compatibility.
6. **Retire.** Publish only sanitized findings and aggregate measurements. Keep private media, paths, transcripts, score keys and credentials out of GitHub. Retire revealed cases before tuning. For a material fix rerun affected regressions and replace exposed holdouts before a new blind claim.

## Decision record

Candidate SHA · reviewer and date · technical · editing · generalization · security · compatibility · blockers and owners · evidence links · decision. Release requires independent sign-off on every gate. A green CI run alone cannot grant stable status.
