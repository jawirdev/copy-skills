# Copy Skills

**Learn the edit. Tell your own story.** · [Bahasa Indonesia](README.id.md)

Copy Skills is a portable AI skill for studying a reference video and adapting its editing style to new material. It combines a [review protocol](skills/copy-skills/references/analysis.md), a [reusable profile](skills/copy-skills/references/example.json) and a [transfer guide](skills/copy-skills/references/transfer.md).

**0.16.5 development (prerequisite reporting and font discovery fixes).** The 0.16.1 security and blind-test hold remains. Review [security findings and upgrade limits](evals/technical-security.md). See the [architecture and compatibility changes](evals/architecture.md) and [release checklist](evals/release-checklist.md). Upgrade the whole folder together. Preview now enforces the [supported frame grid](skills/copy-skills/references/render-reliability.md) and requires a destination with hard-link support.

## Quick start — no master prompt required

**Already installed?** Attach the reference and your photos/clips in one request: “Use Copy Skills to edit these assets like my reference. Adapt it to fit.” You can also send only a reference and ask for analysis.

**Not installed?** In a file-aware chat assistant, share the [repository](https://github.com/jawirdev/copy-skills) and ask it to read [SKILL.md](skills/copy-skills/SKILL.md) plus relevant resources. If it cannot open GitHub, download the [repository ZIP](https://github.com/jawirdev/copy-skills/archive/refs/heads/main.zip) and provide the complete skill folder (or ZIP if the host can extract it). Attach the reference and target assets together, with any required brief. Reading files is session use, not persistent installation. A chat host without file or video access cannot execute the full skill; use supplied frames/audio or a suitable host instead.

The skill works from current inputs, not developer conversation history. It routes by actual tool/media access and asks only for blocking information. See [start guide](skills/copy-skills/references/start.md) and [unfamiliar-style analysis](skills/copy-skills/references/generalization.md). Cross-host usability and genre coverage are not yet validated by agent benchmarks.

See the [compatibility matrix and clean-room tests](evals/compatibility.md) for host folders, platform limits and fallback paths. A short brief is enough, for example “Use A for motion, B for music and my photos for the visuals.” For a fresh edit try “Create a three-second title from simple shapes.”

See the [performance evaluation](evals/performance.md) for measured timing, peak memory, temporary storage and output comparisons. Follow the [render guide](skills/copy-skills/references/render-reliability.md) for preview, parallelism and selective recovery.

For new visual assets, Copy Skills can consult [optional visual companions](skills/copy-skills/references/visual-companions.md) for art direction, image generation, static design or UI. It adapts to the requested aesthetic rather than imposing a house style. No companion installation is required; no automatic external service or hook activation. [Visual evaluation plan](evals/visual-companions.md).

For closely related shots, [motion guidance](skills/copy-skills/references/motion-quality.md) now describes optional continuous virtual-camera compositions, composed layer poses and readable lyric hand-offs. Choose cuts when the intended style benefits; this is guidance, not a new camera engine.

[Independent visual pacing](skills/copy-skills/references/pacing-review.md#independent-visual-pacing-for-speech-lyrics-and-dense-audio) separates audio/text cues from shot boundaries, camera and layer lifetimes. Multiple spoken or sung phrases can share a stable scene; fast audio does not require fast cuts. This is adaptive planning guidance, not an automatic scene detector.

## Install (optional)

With the [Agent Skills CLI](https://github.com/vercel-labs/skills) (Node.js and npm required):

```sh
npx skills add jawirdev/copy-skills --skill copy-skills
```

Choose your supported agent in the installer. For manual installation, copy the entire `skills/copy-skills/` directory, including the license, scripts and references, into the skill directory documented by your agent. No API key or cloud service is required by the bundled scripts.

The skill follows the [Agent Skills specification](https://agentskills.io/specification). Full analysis and rendering depend on the host's actual access to media and execution tools. Installation and rendering have not been verified across every agent.

## Updates

Read the [version manifest](skills/copy-skills/version.json) or ask your assistant to check the current official version once at the start of a project. See [update guide](skills/copy-skills/references/updates.md). A repository link is not a persistent installation; installed and uploaded copies still need an explicit refresh. Offline use remains supported. Checks never install code or replace project files automatically.

## Use with an AI assistant

Copy the complete [copy-skills directory](skills/copy-skills) into your host's skill directory, or provide its contents to a file-aware assistant and ask it to follow SKILL.md. Attach the reference and identify your target assets separately.

> Study the attached reference. Trace cuts, type, motion, colors, sound cues and their timing. Flag estimates and gaps. Export a reusable style.json with no private content.

> Apply this profile to my three clips for a 12-second vertical edit. Keep the reveal sound 40 ms early, use my own colors and copy, then check readability and sync on the rendered result.

A host that only sees sampled images cannot verify every frame or hear a soundtrack. The profile carries editing decisions between sessions without training a model. Use assets you have permission to reuse.

## Adapt instead of copying blindly

Adaptive is the default: preserve the reference's visual intent and distinctive editing relationships while adjusting layout, timing, assets and effects for the user's actual brief. Choose faithful matching for close recreation or creative exploration for more freedom. A different aspect ratio, fewer assets, longer copy or a new soundtrack can require a new timeline. See [adaptive workflow](skills/copy-skills/references/adaptation.md). The optional local `fit_holds.py` helper allocates a new base timeline without violating declared minimum shot durations; it does not make creative decisions or mix audio.

## What it does

| Mode | Result |
| --- | --- |
| Study | Time-coded analysis and reusable style.json |
| Apply | Target timeline, preview or rendered edit when tools permit |
| Compare | Separate evidence and selected techniques per reference |
| Review | Discrepancy log, corrections and verified output when rendering is available |

The bundled renderer handles supported 2D layers; advanced 3D, complex warps and advanced audio mixing need another editor. It is not a video generation model.

## Improve assets without replacing authentic content

[Asset design](skills/copy-skills/references/asset-design.md) permits reconstructing simple graphic elements when it improves the edit, while preserving original photos, footage, brand identity and factual content. [Editable graphics and effects](skills/copy-skills/references/visual-effects.md) supports local shapes, gradients, borders, reveal, shine, extra easing and contain fit. Complex rendering still requires an appropriate external editor.

## External renderers (optional)

The [external renderer bridge](skills/copy-skills/references/external-renderers.md) invokes an already-installed Remotion or HyperFrames CLI for a trusted authored project on POSIX hosts, stages and validates the encoded frame grid, dimensions and audio before publishing. It does not install engines, convert arbitrary profiles to projects or sandbox project code. Check actual engine smoke results and separate licensing. The built-in pipeline remains usable offline.

## Measured pacing and review

The optional local [pacing helper](skills/copy-skills/references/pacing-review.md) provides scene candidates, shot statistics, normalized pacing bins and descriptive reference/target comparisons. It reuses adapted MIT code from Open Edits and REAV, with [attribution and licenses](skills/copy-skills/THIRD_PARTY_NOTICES.md). The review workflow uses separate reviewers when available and verifies changes on rendered output. Candidates and numerical differences do not by themselves prove editing quality.

## Audio and technique cards

Use the [audio guide](skills/copy-skills/references/audio.md) for local loudness, silence, RMS-rise candidates and explicit start/peak/end checks against target audio on a CFR timeline. Use the [technique library](skills/copy-skills/references/techniques.md) for seven original, adaptable layer recipes. [Local finishing](skills/copy-skills/references/finishing.md) supports explicit audio cues, gain, fades, optional sidechain ducking and verified MP4 muxing using FFmpeg. [Optional advanced analysis](skills/copy-skills/references/advanced-analysis.md) estimates beats, spectral accents and local tempo with librosa and regional apparent motion with OpenCV. Review estimates by ear. See [audio test results](evals/audio-sync.md). Optical-flow rendering and advanced mixing need other tools. See [benchmark protocol](evals/benchmark.md) for real-world evaluation targets; results are not yet established.

## Local helpers

From the repository root, use Python 3.11+, FFmpeg and ffprobe. Tested with FFmpeg 7.1.6 and libx264. The first three helpers use the Python standard library. Choose new output paths for every run.

~~~sh
mkdir work
python3 skills/copy-skills/scripts/scan.py reference.mp4 work/review
python3 skills/copy-skills/scripts/retime.py skills/copy-skills/references/example.json 12000 work/plan.json
python3 skills/copy-skills/scripts/roughcut.py work/plan.json work/preview.mp4 first.png middle.mp4 last.jpg
python3 -B -m unittest discover -s tests -v
~~~

1. Inspect scan.json, frames.csv and optional audio.csv. The scanner compares 160 × 90 thumbnails and reports 10 ms audio levels. It measures changes without labeling their cause. Inspect originals for small type, one-frame events and audio context.
2. Use an assistant to write the actual profile after reviewing evidence. Replace the fictional example in the second command. The timing helper scales relative events, preserves fixed durations and sound offsets, and rejects holds below their declared minimum.
3. Supply one square-pixel SDR source per contiguous S shot in timeline order. The silent MP4 preview fits media with black padding, starts clips at zero and freezes the last frame when needed. It omits overlays, transitions and audio. Use an editor or a render-capable assistant for finishing.

## Match typography and effects

If local candidates are inadequate, use [font discovery](skills/copy-skills/references/font-discovery.md) for independent research, licensing and visual comparison. The source list is a starting point, not a limit. No bundled font library or automatic downloader is required.

> Compare my reference and previous cut at corresponding moments. Test local fonts with the same word, measure the layers, correct the most visible deviations and recheck the encoded result. Identify remaining approximations.

See the [measurement guide](skills/copy-skills/references/fidelity.md) and [one-second layer recipe](skills/copy-skills/references/layers.json). Replace the sample regions, word, media and local fonts with your own.

~~~sh
python3 -m pip install -r skills/copy-skills/requirements.txt
python3 skills/copy-skills/scripts/measure.py reference.mp4 --frame 30 --box 80 120 420 280 --light --threshold 100
python3 skills/copy-skills/scripts/match_font.py reference.mp4 --frame 30 --box 150 310 232 65 --text Orbit --fonts medium.ttf bold.ttf --sheet work/font.png
python3 skills/copy-skills/scripts/layers.py work/preview.mp4 skills/copy-skills/references/layers.json work/result.mp4 --asset photo=photo.png --asset title=bold.ttf
~~~

- Measure isolated high-contrast elements. Specify left, top, width and height in pixels. Verify crop boundaries and interfering pixels.
- Compare the reference ink on the first row of the sheet with up to three local candidates. Check spacing, width error and stability across thresholds. A ranked candidate does not establish the exact original font.
- Render keyframed text and images with rounded crops, rotation, horizontal strip displacement, diagonal shadow, blur and glow. Use an upright constant-rate SDR base starting at zero with square pixels. The renderer copies the first optional MP4-compatible audio stream. A silent preview stays silent. Use a capable editor for 3D, complex warps and mixing.

The helpers process local media. Your AI host has its own data handling settings. Keep private footage and transcripts out of public contributions. Use synthetic test inputs and include reproduction steps for bugs. [MIT license](LICENSE).

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup and tests, [CHANGELOG.md](CHANGELOG.md) for changes, and the [skill entry point](skills/copy-skills/SKILL.md). The [evaluation cases](evals/README.md) are manual behavior checks, not published benchmark scores.
