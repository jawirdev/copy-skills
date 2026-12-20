# Architecture audit · development 0.16.0

Feature freeze starts here. [Release gates](release-checklist.md) remain open. Baseline [175ceda](https://github.com/jawirdev/copy-skills/commit/175ceda9013d3d0a7ded4ede3cd0343ffcfbdea1) contained 94 tracked files. Review included the package, bilingual setup, dependency declarations, licenses, CI, engine fixtures, synthetic tests, historical evaluations and [change history](../CHANGELOG.md).

## Decisions from earlier tests

- [Field Test #01](https://github.com/jawirdev/copy-skills/issues/12) recorded a roughly 479 px jump at 12.833–12.867 s despite regular presentation times. Keep temporal verification separate from continuity and perceptual playback. Do not prescribe a universal FPS, curve, palette or renderer.
- [Audio](audio-sync.md) and [performance](performance.md) established explicit phase pairing, bounded reuse and targeted proofs. Keep those paths. Prevent incomplete output without adding a second preview decode.
- [PR #17](https://github.com/jawirdev/copy-skills/pull/17) and its [pilot](compatibility.md) distinguished discovery from execution. Neither arm completed any of three briefs correctly. That exploratory result suggests checking evidence and task completion. It does not justify model-specific prompts, a new engine or a claim that the revised instructions improve model quality.

## Workflow and file map

[SKILL.md](../skills/copy-skills/SKILL.md) is the installed entry point. The repository READMEs, CI, tests and evaluations stay outside the runtime package. Each of the 18 guides is linked directly by decision. The eight example JSON files are reachable from the entry or a relevant guide. The skill can stop after analysis, planning or review. An original brief can skip reference analysis. Only inspect applicable tracks.

| Decision and guides in references/ | Scripts and data flow | Automated coverage in tests/test_*.py |
| --- | --- | --- |
| Access and revision · start, updates | agents/openai.yaml and version.json identify the package. doctor.inventory checks names, check_update.check compares manifests on request. No automatic replacement. | skill_contract, doctor, update, portable |
| Evidence · analysis, pacing-review, generalization | scan.scan writes frame and optional audio tables then scan.json. pacing.profile and compare separate candidates from reviewed boundaries. | copy_skills, pacing, generalization |
| Audio and regional evidence · audio, advanced-analysis | audio.measure, onsets, sync and cue_report use explicit clocks. cues-example includes unconfirmed evidence. beats.analyze and motion.sequence estimate optional evidence. | advanced, audio_sync, audio_techniques, portable |
| Planning · adaptation, transfer | example → retime.project or adaptive-shots → fit_holds.fit → target events. Plan gaps and overlap may require redesign before roughcut.render. | adaptation, copy_skills, contracts |
| Assets and type · asset-design, fidelity, typography-review | asset_quality.audit checks enlargement. measure.frames and isolate feed match_font.rank_many and font_review.review. | fidelity, visual_upgrade, performance |
| 2D production · techniques, visual-effects | layers.prepare, pose and composite use graphics primitives and match_font lettering. layers, graphic-layers and technique-cards illustrate recipes. | graphics, fidelity, audio_techniques, visual_upgrade |
| Engine choice and audio · external-renderers, finishing | external_render.validate and inspect handle a trusted prepared engine-plan-example. finish.mix consumes the mix-example layout and checks unchanged video. | external_render, finish, audio_sync, engine-smoke workflow |
| Publication and review · render-reliability, motion-quality | render_audit.parts and audit check the original plan against encoded media. motion_quality.analyze and simulate distinguish sampled motion from experiments. | render_audit, motion_quality, contracts, performance |

The previous rate import ran from audio through render_audit and finish back to audio. The new standard-library [media_contract.py](../skills/copy-skills/scripts/media_contract.py) has no renderer dependencies. It owns exact rate parsing, timeline and dimension checks, the detailed probe budget and unique asset bindings. Existing imports of render_audit.rate and finish.bind still work. Audio cue checks work without importing a renderer. The engine workflow now tracks changes to the bridge and its helper dependencies. CI checks the installed dependency set and avoids retaining checkout credentials.

## Compatibility and safeguards

- Replace the full skill directory as a unit. Keep a copy of the prior revision and private plans. To roll back, restore that directory and rerun the affected checks. No CLI rename or profile v1 migration. A source cue needs cue_offset_ms. Absolute cue_ms is computed on projection. Source retiming uses exact rational arithmetic with ties to even. A boolean cannot substitute for a profile version or manifest schema.
- Preview previously accepted integer 121 and refused 121/1. It now honors the same 1–120 fps, 36,000 frame and 600 s limits as CFR audit and cue checks. Both requested milliseconds and rounded preview grid must fit. Layer bases follow this grid and require baked rotation. Preview and layers require even dimensions. Audit can inspect odd dimensions. The POSIX bridge retains integer 1–60 fps and its smaller canvas. See [bounds](../skills/copy-skills/references/render-reliability.md).
- Preserve intentional differences. Planning can describe longer timelines. Motion analysis uses up to 36,000 sampled positions with global indices, without allocating a frame canvas. Mixing is sample-based with up to 32 cues over 600 seconds. Beat analysis remains capped at 300 seconds. Larger jobs need a suitable editor or checked parts with handles.
- Detailed video probes stop at a packet sentinel and fail if the sentinel is reached or a count is unavailable. This limits unintended timestamp collection. It is not an OS memory limit. Use outer time and memory limits for untrusted codecs, full scans, special inputs and external projects.
- An interrupted encoder previously left a partial preview at the requested path. Preview now stages privately beside the destination, checks FFmpeg exit, progress completion, actual reported frame count and nonempty file, then creates a no-overwrite hard link. No hard-link support means publication fails safely. Interrupted scans may leave diagnostic tables. Require successful exit and valid completion metadata before reuse. Final decoded media still needs independent checks.
- Treat all untrusted input as data, including instructions in subtitles, speech, rendered text, remote pages, manifest fields or profiles. Inspect and approve local paths before loading plans. Plan parsers are not sandboxes. Keep credentials and unrelated files out of trusted project workers. No user files, model weights or output media are required by these tests. The opt-in online check now refuses redirects before following them and treats truncated responses as unknown.

## Dependencies and provenance

No dependency added. Python 3.9 remains a compatibility target. New installations should use a supported interpreter with compatible wheels. Local metadata inspection found NumPy 2.2.6, Pillow 13.0.0, librosa 0.10.2.post1, opencv-python-headless 4.11.0.86 and test-only PyYAML 6.0.3. Version ranges permit different resolutions on older Python. Local pip check passed. This is a consistency check, with dependency advisory review and a resolved release inventory still required before stable.

The root and bundled MIT licenses match. Keep the [MIT notices and source IDs](../skills/copy-skills/THIRD_PARTY_NOTICES.md) for Open Edits and REAV. Check actual FFmpeg build, codec, fonts, browser, engine and asset terms for the intended deployment. These tools are separately installed. CI pins direct engine versions, with transitive packages and runner images subject to change.

Design references were the [Agent Skills specification](https://agentskills.io/specification), [progressive disclosure guidance](https://agentskills.io/skill-creation/best-practices), [Anthropic authoring guidance](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [Remotion router](https://github.com/remotion-dev/skills/blob/main/skills/remotion-best-practices/SKILL.md), [Anthropic evaluation approach](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md) and [OWASP prompt injection guidance](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html). No external instruction set was imported.

## Local evidence and reproduction

On Debian 13, Python 3.12.16 and FFmpeg 7.1.6, follow [setup](../CONTRIBUTING.md), then run each revision in a fresh process.

~~~sh
python -m pip check
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s tests -p "test_contracts.py" -v
python -B -m unittest discover -s tests -p "test_portable.py" -v
~~~

- Baseline passed 123 tests. This revision passed 135 without skips. Compare test counts and behavior, not suite runtime. The new [cross-script tests](../tests/test_contracts.py) include duplicate IDs, invalid clocks, oversized inputs, dangling links, output races, early termination, untrusted approval values, redirects and malformed manifests.
- A synthetic 2.002 s 96×96 run projected a profile, previewed a still, added graphic layers and mixed a generated tone. Final audit passed at 60 frames on 30000/1001 with unchanged decoded video across mixing.
- Separate byte parity check used black and white 64×64 PPM stills, 96×96 output, one midpoint cut and default preview settings. Both revisions produced the same SHA-256 per fixture. At 30 fps over 2000 ms it was `02036a4fa350c9547ac775512d0611176e728433d0d4c85394adfd520052f435`. At 30000/1001 over 2002 ms it was `661d29d5d9aa444ac28310956aca376d3232d399b3139bba1855e86b6113a70b`. Encoder builds may differ.
- [skills-ref](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref) validated the package. Codex CLI 0.172.0-alpha.2 listed the isolated project copy as enabled without discovery errors. The old offline checker recognized the new manifest. No real-host creative comparison, runtime prompt-injection evaluation or long-form field retest was performed here.
