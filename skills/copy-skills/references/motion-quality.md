# Motion quality and temporal continuity

A fixed frame rate, zero repeated frames, or correct metadata does not establish perceptually smooth motion. Intentional holds, hard cuts, speed changes, strobes and stepped animation can be part of a style. Do not impose a universal max displacement, easing, transition length or 60 FPS on every reference.

## Inspect motion before and after rendering

For each important continuous event, identify persistent layers (camera, background, subject, text, controls), coordinate spaces, pivots and intended hand-offs. Evaluate the composed screen-space transform, not only local keyframes. Carry the ending transform/velocity into the next phase unless a reset or cut is intentional. Inspect at least the neighboring frames around a scene boundary, onset, peak speed, direction reversal and settle. Check stable text/readable holds and unaffected neighbors. A scale reset can move an off-center object even if its local position is unchanged.

Use per-layer motion and blur when the observed effect requires it. Do not blur an entire composition just because the background moves. Use a suitable renderer for motion blur based on the actual shutter/time samples (the bundled 2D Gaussian blur is not physical motion blur). Review at normal speed on the same display, not only stills. Test high-risk sections before full render. Compare at least two plausible curves at the current FPS; then test native higher FPS if it helps and the budget permits. Duplicating/interpolating encoded frames does not recover original authored motion. Recalculate all time-dependent animation/blur and verify audio timing if FPS changes. Preserve intentional snap, impact and rhythm.

## Optional numeric aids

For a single visible layer, export its actual per-frame **screen-space** center x/y (fractions of canvas width/height), positive scale in a consistent basis and unwrapped rotation degrees. Label samples planned or measured; a plan is not encoded evidence. Set boundary true for a hand-off that should be continuous; break_before true only for a reviewed intentional discontinuity. Missing frames are skipped and reported rather than interpolated. Use separate runs for each layer, including foreground and background. For flattened media, measure actual regions using motion.py or manual frame evidence, and record uncertainty; do not invent precise transforms.

~~~json
{"width":1920,"height":1080,"fps":30,"source":"planned","samples":[
{"frame":0,"x":0.4,"y":0.5,"scale":1,"rotation_deg":0},
{"frame":1,"x":0.41,"y":0.5,"scale":1,"rotation_deg":0},
{"frame":2,"x":0.65,"y":0.5,"scale":1.08,"rotation_deg":0,"boundary":true}
]}
~~~

~~~sh
python3 scripts/motion_quality.py trajectory samples.json motion-review.json
~~~

The helper reports largest adjacent changes in pixels, normalized diagonal percentage, relative scale, rotation and change in velocity vector (px/s, not acceleration). Optional project-specific limits use step_diagonal_pct, scale_step_pct, rotation_step_deg, velocity_change_px_s. They flag review candidates, not an automatic reject or aesthetic grade. Use no limits if not justified; inspect the top changes. It cannot distinguish intentional motion from error or track an object by itself.

Compare numerical alternatives at the actual target dimensions. Distances below are fractions of canvas axes; these are fictional examples, not prescribed values.

~~~json
{"width":1920,"height":1080,"dx":0.8,"dy":0,"variants":[
{"fps":30,"duration_ms":370,"curve":"cubic_in_out"},
{"fps":30,"duration_ms":370,"curve":"smoothstep"},
{"fps":60,"duration_ms":370,"curve":"cubic_in_out"}
]}
~~~

~~~sh
python3 scripts/motion_quality.py compare curves.json curve-review.json
~~~

The zero-phase simulation evaluates linear, smoothstep, cubic_in_out and smootherstep on an integer or rational frame grid. It does not replicate actual transition alignment, overshoot, layered movement, optical blur or perceptual smoothness. Pick a candidate by reference intent, timing and readability, render it and inspect the encoded result. Fix discontinuities rather than merely hiding them with blur or higher FPS. Retest audio cues by onset/peak/settle as appropriate. Keep before/after evidence and state remaining unknowns. Do not claim a field-test improvement until a new render is reviewed.
