# Motion quality and temporal continuity

A fixed frame rate, zero repeated frames, or correct metadata does not establish perceptually smooth motion. Intentional holds, hard cuts, speed changes, strobes and stepped animation can be part of a style. Do not impose a universal max displacement, easing, transition length or 60 FPS on every reference.

## Inspect motion before and after rendering

For each important continuous event, identify persistent layers (camera, background, subject, text, controls), coordinate spaces, pivots and intended hand-offs. Evaluate the composed screen-space transform, not only local keyframes. Carry the ending transform/velocity into the next phase unless a reset or cut is intentional. Inspect at least the neighboring frames around a scene boundary, onset, peak speed, direction reversal and settle. Check stable text/readable holds and unaffected neighbors. A scale reset can move an off-center object even if its local position is unchanged.

Use per-layer motion and blur when the observed effect requires it. Do not blur an entire composition just because the background moves. Use a suitable renderer for motion blur based on the actual shutter/time samples (the bundled 2D Gaussian blur is not physical motion blur). Review at normal speed on the same display, not only stills. Test high-risk sections before full render. Compare at least two plausible curves at the current FPS; then test native higher FPS if it helps and the budget permits. Duplicating/interpolating encoded frames does not recover original authored motion. Recalculate all time-dependent animation/blur and verify audio timing if FPS changes. Preserve intentional snap, impact and rhythm.

## Choose a spatial or shot-based sequence

When related subjects, ideas or lyric phrases change too quickly for comfortable asset swaps, compare a continuous virtual camera across a shared composition with a conventional cut-based sequence. This is an optional creative solution, not the new default aesthetic. A common world can be a wide 2D illustration, an editorial canvas, grouped UI, a staged 2.5D scene or an actual 3D scene. Preserve source roles and the reference's intentional cuts, pacing and visual character. Use cuts or motivated transitions for a distinct place/time, a deliberate impact, an impossible or distracting camera journey, a footage change that cannot share geometry, or when continuous movement would harm readability. Do not make every scene a single take.

- Plan focal areas and camera stops together with the timeline. Place related assets in world coordinates; reserve meaningful negative space, off-screen coverage and room for type. Compose the view at every key stop AND during travel. Expand backgrounds only where authorized, without inventing factual content or stretching subjects. Use adequate source resolution at peak zoom and bounded tiles/visible regions rather than an arbitrarily huge raster.
- Use a parent/null rig or equivalent shared transform for world layers when supported; attach local object animation independently. In 2D, an unrotated orthographic view maps world position p to screen position c + s*(p-q), where c is the screen anchor, q the camera's world-space target and s the positive zoom. Use the same coordinate units and scale basis for all layers. Apply transforms around consistent pivots; a moving camera target moves the world in the opposite screen direction. If rotation is needed, use the inverse camera rotation in the world-to-view transform. A 2D pan/zoom is not a recovered 3D camera or perspective.
- Animate camera position, zoom and optional rotation as a coordinated path. Match pose and intended velocity across connected segments; use continuous tangents or explicit matching key poses where feasible. Ease into/out of stops, not mechanically at every keyframe; avoid repeated stop-start motion, gratuitous zoom pulses, unmotivated reversals and independent scale resets. Preserve deliberate rhythmic snaps. Plan travel distance, readable duration and acceleration together. For fast music, a short pan, a held composition with local animation or a cut may outperform a long sweep.
- Keep lyrics/subtitles or essential interface labels in screen space when that improves readability; allow world-anchored typography when it serves the reference. For rapid vocal delivery, group adjacent words/phrases without omitting required content, use timed progressive reveal or selective emphasis and maintain a clear active phrase. An outgoing layer may briefly defocus, move or fade only after its intended readable hold; do not blur the active lyric or make it lag. Simplify conflicting layers before adding effects. Check the actual audio alignment, not just assumed beats.
- Use masks, overlap, depth ordering and local secondary motion to motivate changes where supported. A shared element can bridge two different shots without a literal common world. Do not hide a geometry jump behind blur; fix the path or choose an intentional cut. Parallax is optional, modest and subject to the reference; avoid claiming genuine depth from a flat asset.

For dense text or audio, keep a shared scene over multiple cue groups rather than automatically creating a new camera segment for each one. See [independent visual pacing](pacing-review.md#independent-visual-pacing-for-speech-lyrics-and-dense-audio). A stable composition is a valid solution. To alternate subject/text balance, arrange different text anchors or staged focal areas around a persistent subject and use planned reframing, screen-space layout changes or appropriate depth projection. Pure 2D pan/zoom cannot reverse the relative left/right order of two fixed world points; avoid claiming that it can. Do not require the subject to slide or regenerate simply to change emphasis. Prefer a comfortable path with useful holds; if the camera itself creates overload, shorten it, keep it still or choose a justified cut.

## Multi-axis camera and optional depth

Do not assume a horizontal carousel. A camera path may combine horizontal and vertical translations, diagonals, curves, upward/downward travel, push/pull and restrained roll or pitch/yaw where supported. Choose the direction from visual geography, attention and rhythm; use a focal target and suitable keyframe tangents. Plan intermediate coverage and text-safe areas, not only the start and end. Pan/tilt are angular movements in a real camera; truck/pedestal/dolly are position changes. A planar crop translates/scales a rendered view; a roll rotates it, but neither creates true perspective.

Choose depth only when it serves the brief. In 2.5D use separated foreground, midground and background planes at deliberate depth offsets, with authored occluded areas or sufficient bleed and a coherent camera projection. Use a parent/null-equivalent camera rig, animate X/Y/Z and pitch/yaw/roll if the renderer supports them, and keep local object transforms independent. Test parallax, occlusion order, perspective, foreshortening, depth-of-field, near-plane clipping and texture resolution. Do not bend flat character art or reveal unavailable back sides just to simulate an orbit. A shallow parallax approximation may be sufficient; a full orbit or changing viewpoint of solid geometry needs genuine 3D assets and a capable renderer. Preserve intentional flat aesthetics; keep essential text screen-anchored or deliberately world-anchored and readable.

## Implementation and verification

The bundled layers.py renderer supports independent layer keyframes, not native parent/null hierarchies or a virtual camera. For compatible 2D work, compute composed poses from a shared camera path in a private project plan, or use an already authorized renderer with groups/camera support. A simple precomposed canvas crop/scale is another option when separate text and local motion are preserved as needed. Do not pass invented camera/null keys to the bundled renderer. For nonlinear composed transforms, sample at the target frame times or verify interpolation between keys; maintain positive scale and correct pivots. Account for crop, masks, alpha, order and screen-space motion. Follow [render reliability](render-reliability.md) for actual capabilities, resource limits, staging and verification. No automatic engine install or new dependency is required.

Test the highest-risk connected segment (including the hand-off) at delivery framing and FPS before committing the full sequence. Compare a simpler viable cut or shorter camera path if the result is uncomfortable. Review actual encoded playback where available and inspect adjacent frames at boundaries, fastest travel and settles. Check unintended jumps, clipped or exposed canvas edges, offscreen assets, texture enlargement, background/foreground alignment, lyric readability, cue timing and whether the motion preserves the intended aesthetic. Evaluate spatial continuity and meaningful pacing, not simply more motion or higher FPS. Retain the better version, explain material limitations and stop when the edit meets the brief. Mark uninspected motion unverified.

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
