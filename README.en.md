# Copy Skills

**Learn the edit. Tell your own story.** · [Bahasa Indonesia](README.md)

Copy Skills is a portable AI skill for studying a reference video and adapting its editing style to new material. It combines a [review protocol](skills/copy-skills/references/analysis.md), a [reusable profile](skills/copy-skills/references/example.json) and a [transfer guide](skills/copy-skills/references/transfer.md).

## Use with an AI assistant

Copy the complete [copy-skills directory](skills/copy-skills) into your host's skill directory, or provide its contents to a file-aware assistant and ask it to follow SKILL.md. Attach the reference and identify your target assets separately.

> Study the attached reference. Trace cuts, type, motion, colors, sound cues and their timing. Flag estimates and gaps. Export a reusable style.json with no private content.

> Apply this profile to my three clips for a 12-second vertical edit. Keep the reveal sound 40 ms early, use my own colors and copy, then check readability and sync on the rendered result.

A host that only sees sampled images cannot verify every frame or hear a soundtrack. The profile carries editing decisions between sessions without training a model. Use assets you have permission to reuse.

## Local helpers

From the repository root, use Python 3.9+, FFmpeg and ffprobe. Tested with FFmpeg 7.1.6 and libx264. No Python package installation is required. Choose new output paths for every run.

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

The helpers process local media. Your AI host has its own data handling settings. Keep private footage and transcripts out of public contributions. Use synthetic test inputs and include reproduction steps for bugs. [MIT license](LICENSE).
