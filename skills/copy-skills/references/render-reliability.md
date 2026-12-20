# Render reliability for every engine

A container can appear to have the correct duration because its audio is complete while the video is missing frames. A successful process, metadata duration, unique frame hashes or a valid MP4 alone is insufficient.

Before production freeze the intended frame grid, dimensions, audio expectation, asset/recipe revision and output path. Choose FPS based on the reference, target platform, real motion, audio and resources, not a mandatory high FPS. Keep originals and previous valid outputs. Use a short full-resolution proof for demanding effects. For custom or parallel rendering, cap concurrency to observed resources; record each worker's exit status independently, not only the last shell command. Never publish partial output.

## Match the tool to the grid

- Local preview, layers and CFR audit support 1–120 fps, 1–36,000 frames and up to 600 seconds on the actual frame grid. Use integer FPS or a ratio like 30000/1001. Both dimensions must be 16–7680 pixels, at most 7680 × 4320 pixels in total. Use even sides for preview and layers. The bridge is stricter at integer 1–60 fps, even sides up to 3840 and at most 3840 × 2160 pixels total.
- Detailed probes for layers, bridge and audit stop at 72,001 video packets and reject a probe reaching that limit. This allows extra packets per frame. It does not bound every codec allocation. Use a suitable editor or verified shorter parts when a tool cannot cover the requested grid. Never silently reduce the delivery target.
- Use fresh MP4 paths in a private directory on a filesystem supporting hard links. The preview waits for successful encoder completion and expected frame count (30 minute timeout). Always inspect the resulting media. A progress report is insufficient for final verification.

## Choose work by cost

- Use a silent proxy at target aspect ratio and FPS for timing. Check demanding transitions, text, effects and sync in short full-resolution proofs. Keep global frame indices, random seeds, audio origin and any temporal handles. Change only the range under test. Validate the final export independently.
- Benchmark a representative section with one worker first. Measure total process-tree memory, CPU time, wall time and scratch space including encoder threads and concurrent I/O. Respect job quotas, competing work and a safety margin. Increase parallelism only if a repeated trial improves throughput with headroom. If memory grows, test shorter producer batches into one continuous encoder when scene state can be reconstructed. Compare decoded frames and timestamps across seams before reuse.
- Keep fixed assets and settings during a run. The bundled tools share only in-job data. Across attempts require unchanged input and output digests, selected streams, time base, recipe, fonts, assets, parameters, seeds, skill and engine versions. Invalidate dependent work when any key changes or is unknown. Never trust a filename or a completion marker alone. Keep any project manifest private.
- For layers.py, --stall-seconds sets the probe timeout and maximum interval without frame progress (default 180 s). Raise it for known slow probes or frames. A timeout interrupts the FFmpeg pipes and withholds publication. Use an outer job limit for stuck Python/native code or custom workers. Bound retries and inspect failure before restarting.

## Audit the actual media

Use the optional renderer-independent helper on a zero-start CFR MP4 (integer or rational FPS such as "30000/1001", up to 120, 36,000 frames and ten minutes). It checks decoded frame count, integer presentation ticks against the planned grid (one container tick rounding), video stream duration, dimensions, orientation/SAR, audio stream count/start/duration and full decode. For final audio it reuses the existing true-peak meter (-1 dBFS review limit). Default audio start is 0 and duration equals intended video duration, with 25 ms tolerance. Override only for known intentional audio offsets/tails; do not trim a supplied soundtrack just to satisfy a default. Audio timestamps/duration use stream metadata, not proof of creative cue sync or all audio packet timestamps.

~~~json
{"width":1920,"height":1080,"fps":30,"frames":300,"audio":"present"}
~~~

~~~sh
python3 scripts/render_audit.py final staged.mp4 audit-plan.json final-report.json
~~~

Use a new report path. A nonzero status or exception blocks final promotion. For other formats, longer/VFR jobs or unsupported metadata, use actual source timestamps and equivalent checks in a capable editor; do not claim a pass. Check actual encoded content and normal playback separately. The original finish.py verifier remains available.

## Parallel render and selective recovery

Use contiguous half-open global frame intervals [start,end), each part encoded with local zero-start CFR timestamps and **no audio**. A private manifest records the frozen production revision, complete target plan, each unique part ID/path, actual worker exit code (null for unknown) and revision. Example:

~~~json
{"revision":"scene-plan-r3","plan":{"width":1920,"height":1080,"fps":30,"frames":300,"audio":"present"},"parts":[
{"id":"P1","path":"part1.mp4","start":0,"end":150,"exit_code":0,"revision":"scene-plan-r3"},
{"id":"P2","path":"part2.mp4","start":150,"end":300,"exit_code":null,"revision":"scene-plan-r3"}
]}
~~~

~~~sh
python3 scripts/render_audit.py parts parts.json parts-report.json
~~~

The helper validates complete ordered ranges, declared process results/revision, actual part grids, stream signatures and local file hashes. It lists failed/unconfirmed intervals for selective re-render, not automatic retries. If the manifest is invalid, fix the plan before rendering. After a failure isolate its actual cause; do not assume OOM from "Killed". Reduce concurrency or adapt the renderer as evidence warrants. Retry only affected ranges if the frozen plan, dependencies, assets and global time/random state are unchanged. Temporal effects may require overlapping context; render with handles and trim to the correct output range, or rerender the dependent group. Record the new exit code and re-audit; use fresh paths and verify hashes before joining. Stream signature agreement is not a proof of codec compatibility, global scene content/order or concatenation safety. Join only verified parts using a suitable editor, then run the full final audit against the original target, not a duration inferred from the joined file. Retain the audio clock and check boundaries at playback speed. Publish only the checked final, with no overwrite.

Technical success cannot establish visual fidelity. Read [motion-quality.md](motion-quality.md) for temporal review.
