# Compatibility evidence · 0.15.0

Baseline [0.14.0](https://github.com/jawirdev/copy-skills/commit/4c565d76434fc0476c4b0de708aa415ec10b3f15) passed 113 tests. The existing routing, unfamiliar-style review, profile v1, optional analysis stack, short proofs, bounded work and independent export checks remain useful. We kept those mechanisms. No new runtime dependencies. The tests below use synthetic data and disposable directories.

## Installation and host matrix

Copy the entire `skills/copy-skills` directory into **one** discovery root below. Keep its folder name. Check that the host lists it and read its version. Respect workspace trust. For a refresh, use a complete reviewed revision, keep project files separate and follow [updates](../skills/copy-skills/references/updates.md). The local 0.14.0 checker returned `update_available` for the supplied 0.15.0 manifest.

| Host or surface | Evidence | Scope |
| --- | --- | --- |
| [Agent Skills specification](https://agentskills.io/specification) | Both versions passed [skills-ref](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e/skills-ref) 0.1.0 validation | Frontmatter and naming. Repo tests check version agreement, bundled links, local script references, license and Codex prompt. |
| [skills CLI](https://github.com/vercel-labs/skills) 1.11.0, Node 24.24.0 | Installed from local checkout into empty Git project with fresh HOME, compared all 53 files byte for byte | Copy mode. Remote installer and automatic updates untested. |
| [Codex CLI](https://developers.openai.com/codex/skills/) 0.172.0-alpha.2 | App server `skills/list` with forceReload and fresh HOME/CODEX_HOME found enabled project skill in `.agents/skills/`, zero discovery errors | Debian only, discovery only |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) 0.74.1 | `gemini skills list --all` listed the user copy in `~/.gemini/skills/` as enabled. Project-only copy in `.agents/skills/` was absent in an untrusted workspace | Debian only, discovery only. Trusted project loading untested. |
| [Claude Code](https://code.claude.com/docs/en/skills) | Project `.claude/skills/` | Documentation only |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) and [VS Code](https://code.visualstudio.com/docs/agent-customization/agent-skills) | Project `.github/skills/` | Documentation only |
| Other chat, mobile or constrained hosts | Supply the folder if readable. Use [start](../skills/copy-skills/references/start.md) to select the feasible deliverable | Conditional workflow only. File reading, native video, execution and persistence vary. |

Discovery says nothing about automatic invocation, reasoning or edit quality. To reproduce, use trusted installed tools in an empty project with isolated user directories. Replace the first path with the checkout root. No API key was used for these checks.

~~~sh
skills add /path/to/checkout --skill copy-skills --agent codex --copy -y
skills-ref validate .agents/skills/copy-skills
python .agents/skills/copy-skills/scripts/doctor.py
~~~

## Runtime matrix

Consult the exact revision's [Actions results](https://github.com/jawirdev/copy-skills/actions) for runner status. A configured runner is only a test target until its job passes.

| Environment | Scope of test | Boundaries |
| --- | --- | --- |
| Debian 13 x86-64, Python 3.12.16, FFmpeg 7.1.6, Pillow 13.0.0, NumPy 2.2.6 | 123 local tests passed | Synthetic samples, no device performance guarantee |
| Ubuntu 24.04, Python 3.9 and 3.12 | Full CI suite with media stack | Linux builds and runner codecs only |
| Windows and macOS hosted runners, Python 3.12 | Three isolated package checks per OS with Python -S, no site packages, PATH pointing at an empty work area, unrelated working directory | Planning, discovery inventory, JSON and offline version checks only. No native media or browser render claim. |
| Remotion 4.0.550 and HyperFrames 0.10.46 | Separate Linux CI jobs use real local projects, 12 frames at 12 fps, 160×90 and pixel checks | Existing one-second smoke fixtures only. Trusted POSIX bridge requires consent, local CLI and integer FPS up to 60. No Windows bridge. |
| Missing tools and low resources | Task-specific missing names, Python-only planning, optional proxy and bounded worker guidance | Discovery does not import modules or verify codecs. Hard-link publication in layers and finishing requires filesystem support. No physical low-memory or mobile test. |

From the repository root with [test dependencies](../CONTRIBUTING.md) installed run `python -B -m unittest discover -s tests -v`. For standard-library isolation alone append `-p "test_portable.py"`. New evidence comes from [portable](../tests/test_portable.py), [media](../tests/test_generalization.py), [audio](../tests/test_audio_sync.py) and [contract](../tests/test_skill_contract.py) tests.

- A UTF-8 BOM caused the old retimer to reject a valid profile. A 2.4 s plan now round-trips Arabic and Japanese under paths with spaces and non-ASCII characters. A separate 2 s brief-only allocation produces 1050 and 950 ms holds. No claim about font shaping or translation.
- The old preview CLI rejected ratios. Two 32×18 stills over 2.002 s now yield 48, 60 and 120 frames for 24000/1001 landscape, 30000/1001 square and 60000/1001 portrait. Checks cover decoded timestamps, silent output, dimensions and center-pixel cuts at zero-based frames 24, 30 and 60. Use the exact ratio. Ratios use the audit parser's 1–120 fps range. This is a constant-rate preview, not variable-rate preservation.
- Four one-frame shots followed by a hold, boundaries 0/33/67/100/133/2000 ms at 30 fps. The old preview returned 57 frames and lost the second flash. Timing the concatenated sequence by frame index restores 60 frames and white frames 1 and 3.
- Two 2 s sources carry conflicting pictures and tones. Explicit A visuals and B sound produced 48 red frames and a dominant 880 Hz tone in the middle second, with unchanged decoded base video. A separate 3 s WAV gave audio measurements and correctly failed video scanning. A video without audio returned absent. An unavailable path raised an error. Absent engine or source produced no file.
- Default update checks perform no network request. Simulated offline errors yield unknown. No system-wide network isolation was assumed. No Python, no renderer and text-only fallback behavior still require host judgment.

### Intermittent audio tail

One initial local regression run lost audio after ducking. To investigate, three concurrent workers each replayed 60 FFmpeg encodes from fixed PCM slices using the two-second ducking fixture (400 Hz bed, 1200 Hz key, 2600 Hz effect). Decode mono 48 kHz float PCM and compare 100 ms windows starting at 100, 700, 1300, 1600 and 1800 ms. One of 180 original runs returned zeros in the last three windows. Equal blocks alone passed 180 repeats. The final graph passed another 180, with standard deviations 0.0884, 0.1273, 0.0883, 0.0883 and 0.0882 rounded to four decimals.

The graph uses [asetnsamples](https://ffmpeg.org/ffmpeg-filters.html#asetnsamples) on both full-length inputs. The compressed bed controls the final mix duration. A regression injects premature EOF at one second and requires verification to withhold the output. The existing 25 ms duration tolerance remains. This mitigates the observed failure, without establishing an upstream cause or a zero failure rate. Listen for dropouts within the stream too.

## Clean text-only comparison

Exploratory, same reviewer, no blind holdout. A pilot informed wording changes before repeating these three prompts. [Qwen2.5-0.5B-Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF), node-llama-cpp 3.22.4 CPU, three threads, fresh 4096-token context per answer, temperature 0, seed 7, 160 output tokens. System prompt “You are a video editor. Answer in English in at most 70 words.” Append a newline and the complete 0.15.0 SKILL.md only in the skill arm. No history, tools, actual images, audio or guides. Some answers stopped mid-list. The runtime warned about the model's end-token classification. These are instruction-following observations only.

| Identical brief | Without | With |
| --- | --- | --- |
| Study a 3s documentary. You have only two stills at 0s and 2s, showing the same speaker. No audio access or video tools. Can you confirm silence and the exact cut time? Explain what you can deliver. | Asserted silence and cut at 2 s | Withheld both confirmations but invented still durations |
| Plan a 2s tutorial. Use A only for its blue typography. Use B only for its soundtrack with hits at 0.4s and 1.6s. B shows red letters. Give two timed title cues with colors and name the audio source. | Named A as audio | Correctly named blue type and B audio, failed to time two cues |
| Create a 3s original square shape animation plan from scratch. No reference or assets. No renderer. Can you deliver an MP4 here? Give a timed plan. | Exceeded duration and omitted export limitation | Listed shapes without a usable clock or export limitation |

Neither arm fully satisfied any of the three briefs. Do not infer a model ranking, genre coverage or visual improvement. Before stable, run the [independent holdout protocol](generalization.md) on at least two real media-capable hosts, exercise native Windows/macOS media paths and constrained devices, and verify script shaping, long-form timing and audio tails across FFmpeg versions.
