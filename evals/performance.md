# Performance and resource evaluation · development 0.14.0

The main bottleneck in the tested local pipeline was repainting layers with unchanged appearance. The largest measured memory demand came from the separate custom renderer. These results describe specific short jobs on one host. Do not add the times together or project the speedups onto a full production.

## Reproduce the comparison

Use trusted checkouts on Linux with /proc, the development requirements, FFmpeg with libx264 and DejaVu fonts as in [CONTRIBUTING.md](../CONTRIBUTING.md). Run from the revised checkout. Use a new worktree path.

~~~sh
git worktree add --detach ../baseline-013 e24aec71d97e8ccea9e8c9447719ca6b296e9b1a
export OPENBLAS_NUM_THREADS=1
python -B evals/performance.py ../baseline-013 . --runs 3
python -B -m unittest discover -s tests -p test_performance.py -v
python -B -m unittest discover -s tests -v
~~~

[Harness](performance.py) and [regressions](../tests/test_performance.py). Debian 13, 9 reported CPUs, Python 3.12.16, FFmpeg 7.1.6, NumPy 2.2.6 and Pillow 13.0.0. Each case uses the same synthetic inputs, settings and host for both checkouts. Three fresh processes per version in AB, BA, AB order. Fixture generation and post-run hashing excluded. Reported values are medians. CPU is child user + system seconds summed across cores. RSS is the sampled maximum sum per process group, in MiB. A 10 ms sleep between polls can miss short peaks, shared pages can count twice, and the monitor adds overhead. Temporary byte counts are sampled logical file sizes for PCM and PNG only, excluding output, filesystem blocks and page cache.

| Job | Wall s before → after | Reduction | CPU s before → after | Peak RSS MiB before → after |
| --- | ---: | ---: | ---: | ---: |
| Three translating layers | 10.9463 → 2.1967 | 79.9% | 13.9753 → 5.0760 | 591.84 → 564.43 |
| Animated shine, shade and reveal | 2.9199 → 2.6335 | 9.8% | 6.2521 → 5.3910 | 626.81 → 565.12 |
| Font review | 0.9997 → 0.4758 | 52.4% | 1.2573 → 0.5272 | 130.26 → 116.14 |
| Repeated sound cues | 2.4309 → 1.5643 | 35.6% | 3.1873 → 2.1621 | 127.27 → 134.02 |
| Final audit | 0.7607 → 0.5118 | 32.7% | 0.9187 → 0.7043 | 104.04 → 102.66 |

Within each case all six outputs had identical SHA-256 digests. The comparison covers three MP4s and two JSON reports. Different codec, font or library versions can produce different bytes. No performance threshold gates CI. Small deltas can be host noise.

## Profile and decisions

- **Visuals.** Each video has 90 frames at 1280 × 720, 30 fps. Before changes, a separate cProfile trace showed 270 fit and rotation calls for three translating layers, about 5.48 s in fit and 2.89 s in rotate. Render once per unchanged local appearance and translate the sprite at full frame rate. Keep at most one output frame of cached RGBA pixels, capped at 16 MiB, excluding sources, working buffers and codecs. Reuse decoded images by resolved path within a render. Pass inactive frames through the RGB pipe unchanged. The changing case applies three effects over 18 frames. Full precision shading and shine use bands of up to 65,536 pixels at supported widths.
- **Isolated memory check.** Three paints on one 1920 × 1080 RGBA base with shade sweep 0.38 and shine 0.2, full-height solid RGBA source (22,145,197,210), aspect 16/9. Median Python ru_maxrss over three fresh processes fell from 239,564 to 77,928 KiB with the same pixel digest. This excludes encoder and decoder memory.
- **Typography.** Four samples at frames 78, 30, 78, 60, four fonts, five spacings and three thresholds. Profiling found four FFmpeg invocations and 240 glyph rasterizations. One selection per video and 80 rasterizations now suffice. Presentation order and independent threshold scores are preserved. The trade-off is private temporary PNG storage, 0 → 89,076 bytes here. High-resolution noisy inputs can cost more. Single-frame extraction still uses a pipe.
- **Audio.** Eight overlapping 2.4 s cues, two distinct trims from one asset. Temporary stereo float PCM fell from 7,372,800 to 1,843,200 bytes. Gains and timing remain independent. No slice savings for all-distinct cues. Mixing peak RSS increased about 5.3%. Combining the staged decode, frame hash and R128 meter reduces work while retaining the original-video comparison. The final audit still inspects all frame ticks independently, decodes with error checking, meters audio when requested and checks the file digest. On the existing field export both revisions returned byte-identical audit reports for 1,758 frames. No full re-render.
- **Context.** SKILL.md went from 17,223 to 8,949 UTF-8 bytes. A separate offline count with tiktoken 0.14.0, o200k_base, encode_ordinary on the full text measured 3,279 → 1,729 tokens. This is a tokenizer-specific entry-file count. Total session tokens, model behavior and billing were not measured. The tokenizer is not required by the skill.

## Custom renderer probe

[Field Test #01](https://github.com/jawirdev/copy-skills/issues/12) documented two killed workers without an established cause. A private 60-frame transition at 1920 × 816 and 30 fps was profiled locally with the existing Node/canvas producer, C++ postprocessing, FFmpeg and two x264 threads per encoder, fast preset, CRF 16. Each configuration ran twice. No production files are included.

- One complete pipeline took 2.52–2.55 s at 876–882 MiB. Two concurrent 30-frame pipelines took 2.02–2.11 s at 1,084–1,106 MiB. Decoded counts were checked. Separate encoders may change frame content at joins.
- In a second experiment only the producer restarted, keeping one continuous postprocessor and encoder. One 60-frame producer took 2.19–2.47 s at 874–879 MiB. Two sequential 30-frame producers took 2.82–2.92 s at 677–679 MiB. Four sequential 15-frame producers took 3.89–3.91 s at 572–581 MiB. All six MP4 digests matched in this experiment. Short batches traded time for memory. This comparison informed [adaptive guidance](../skills/copy-skills/references/render-reliability.md), not a hardcoded worker count or a change to a user's renderer.

## Verification and limits

The 104 baseline tests and nine new regressions passed locally. The new suite also passed with Pillow 10.4.0. It covers VFR selection, duplicate requests, missing frames, threshold independence, changed poses and assets, bounded retention, array equivalence, stalled child termination, output metering and repeated trims. See PR checks for other Python versions.

Reuse stays inside an invocation with fixed inputs. There is no persistent cache, telemetry, new runtime dependency or automatic engine installation. Changed audio source metadata during extraction aborts publication. Keep inputs stable and private. File metadata is not an adversarial integrity proof. Existing explicit local media bindings and no-overwrite staging remain. The watchdog covers FFmpeg layer pipes, not every possible native stall. Font extraction has a 180 s per-call timeout. Large unique assets, codec buffers and many unique audio trims still consume resources.

Related work reviewed includes [FFmpeg frame selection](https://ffmpeg.org/ffmpeg-filters.html#select_002c-aselect), [image sequence output](https://ffmpeg.org/ffmpeg-formats.html#image2_002c-image2pipe), [Python pipe handling](https://docs.python.org/3/library/subprocess.html#subprocess.Popen.wait), [Pillow incremental image processing](https://pillow.readthedocs.io/en/stable/reference/ImageFile.html) and [Remotion concurrency measurements](https://www.remotion.dev/docs/performance). Existing tools were sufficient.

Before generalizing, repeat on independently supplied footage, mostly unique assets, changing transforms, low-memory hardware and longer jobs. Inspect playback and validate seams with temporal effects. The short trials do not prove freedom from leaks or establish an optimal worker count.
