# Close matching and correction

Work from the actual reference and target render. Earlier chat summaries can locate sources but cannot establish visual evidence. If a prior cut exists, compare it first. Keep the user's intentional content changes separate from editing errors. Store all crops, text, file paths and private comparisons in the project work area. Keep shared examples synthetic.

## 1. Align and measure

Use presentation times from the scan. Pair the same phase of each event, including the frame before onset, onset, maximum, recovery and first stable frame. Match by action if durations differ. Check every intervening frame for fast effects. Never assume equal frame indices across videos. Use full display resolution, correct orientation and the same display aspect. Compare normalized coordinates, not raw pixel counts.

For a single isolated shape, use a crop with a little clean background. All examples run from the skill directory and use fictional inputs.

~~~sh
python3 scripts/measure.py ref.mp4 --frame 30 --box 80 120 420 280 --light --threshold 100
~~~

The region is left, top, width, height in pixels. Default foreground is darker than threshold. Add --light for bright text or objects. The tight box includes **every** qualifying pixel. Inspect for noise, other objects, clipping and touches_crop. Reject contaminated measurements. Repeat at neighboring thresholds or trace corners manually if contrast is poor. Use a stable edge for objects that change brightness. During a dark sweep the foreground may drop below the example threshold. Sample local luminance again before marking an element absent. The center and size fields are fractions of frame width and height. For rotation use the projected outline for comparison and a level pose to estimate scale.

For example, an axis-aligned card measured at 0.30 width instead of 0.24 needs a scale factor of 0.80 about its anchor. Check both axes. A mismatch in aspect may require a frame and a crop or fit decision. Never squash the subject. For a face or group near the edges, preserve the whole image inside the frame or recompose. Record intentional differences.

## 2. Resolve type before animating

- Group text by role and separate baked-in type, captions, background echoes and overlays. Inspect at least two clean moments or different words per role where possible. Record diacritics, dot shape, counters, terminals, baseline, x-height, stroke, line gap, fill, outline, shadow and tracking. Use plain, unblurred frames. Avoid matching against a transition.
- Prefer a supplied font file or confirmed project metadata. If those are unavailable and local faces are insufficient, consult [font discovery](font-discovery.md) and expand the search when permitted. Compare multiple available faces and weights using the **same** known string. Use an isolated substring if another layer overlaps. Level a clockwise tilt with a positive --deskew in degrees. For example,

~~~sh
python3 scripts/match_font.py ref.mp4 --frame 30 --box 150 310 232 65 --text Orbit --fonts medium.ttf bold.ttf other.otf --sheet proof.png
~~~

The sheet contains the source ink then up to three candidates in rank order. Distance is absolute mask difference divided by union mass at equal visible height. Smaller is better within a trial. Inspect width_error_px, spacing and distinct glyphs. The helper also retests the leader at threshold ±20. When unstable, touching an edge, closely tied, clipped, very small or missing glyphs, seek cleaner evidence. Check another word. A winning candidate is an approximation even when stable. Report alternatives and unresolved differences. Do not claim an exact face without independent evidence. Use a supplied exact font if available. Never silently substitute a default font.

- Use local static TTF/OTF faces with coverage verified visually. Simple ASCII tracking trials use increments of 0.02 em from −0.04 to +0.04. Other scripts use default shaping and spacing. For complex scripts, ligatures, variable axes or perspective distortion, verify in a capable typesetter. Fit visible ink height before spacing. With changed copy, preserve hierarchy, word rhythm and safe margins. Rewrap instead of stretching glyphs.

For multi-sample comparison and text motion, read [typography-review.md](typography-review.md). Reject clipped/unstable evidence; compare several clean known strings. Check final layout, readable holds and actual glyph coverage before animating.

## 3. Build the layers

For every visible effect record its ID, owner layer, stacking order, mask shape, anchor, start, peak, last active frame, recovery, units, interpolation and audio cue. Inspect what **stays fixed**. A displacement affecting a card edge should leave separate controls intact. Distinguish an actual duplicate from motion blur by following both contours. Distinguish a moving light boundary from a whole-frame flash. Rebuild the base pose first, then masks, echo layers, deformation, blur, glow and grade in the observed order. Check each layer alone and combined.

Copy [layers.json](layers.json) to a private target file and replace its demo values with measurements and the target plan. It is a separate render recipe in target time. Bind each asset explicitly on the command line. Use Python with Pillow 13+ and NumPy 1.23+, ffprobe and FFmpeg with libx264.

~~~sh
python3 scripts/layers.py base.mp4 target-layers.json render.mp4 --asset photo=portrait.png --asset title=chosen.ttf
~~~

- Use a local upright SDR base with even dimensions, square pixels, constant frame rate and timestamps starting at zero. Bake rotation first. Preserve all A/V offsets if conforming. The helper re-encodes the video and copies the first optional MP4-compatible audio stream. Check the result's sync and duration. Supply a mixed base or finish sound separately.
- Stack entries back to front. Use unique id, asset, absolute start_ms and exclusive end_ms, then keys with local ms from zero. Repeat the same properties at each key. The last pose holds. Use linear, smooth, ease_in, ease_out or step per layer. Enter per-frame keys for discontinuities and additional poses for overshoot. Use separate timed layers for echoes and word staggering.
- Set height as a fraction of canvas height before rotation. Center x and y are fractions from top left, both default to 0.5. Positive angle rotates clockwise in degrees. Opacity ranges from 0 to 1. For text use one line per layer, RGB color and tracking_em. For images, optional aspect is width divided by height with center crop, radius is a fraction of the shorter side. Omit aspect to preserve the complete image, or use fit: contain with an explicit aspect to fit without cropping. Prepare a transparent fitted card externally if cropping would hide content.
- The soft diagonal shadow moves from clear at sweep −0.1 to fully shaded at 1.1. shade controls strength. After rotation, band_y and band_h specify one horizontal strip as fractions of layer height. shift displaces it by a signed fraction of layer width, leaving a transparent gap. blur and glow are pixel radii. Then opacity and placement apply. Unsupported parameters fail. For generated shapes, gradients, rectangular reveals and layer-local shine, see [visual-effects.md](visual-effects.md). For multi-band noise, mesh warp, custom mattes, 3D camera, optical motion blur or a different stack, implement in another renderer or editor. Never silently drop an important visible effect or replace it with a generic preset. In adaptive or creative mode, an intentional omission or alternative is valid if it serves the target and is recorded with a reason.

## 4. Verify the encoded output

Compare the same crops again after encoding. Keep one row per event with reference time, target time, metric, before, desired, after, evidence and status (matched within stated tolerance, approximate, intentionally changed, missing, unverified). Include unaffected neighboring elements. Inspect spatial drift, letter shape and baseline, mask extent, peak displacement, hold duration, cue offset and decaying tails. When content differs compare geometry and timing rather than raw picture similarity.

For intentional adaptations, compare against target-specific success criteria (e.g. the entire subject remains visible, the text is readable, the new cue lands on the new beat). Do not flag an approved or justified design difference merely because its original geometry differs. Check its effect on the selected reference traits too.

Use measurement uncertainty and the user's request to set tolerances. For clean frame-accurate inputs start by investigating offsets over one displayed frame or one percent of the canvas. For sharp text inspect even a one-pixel baseline change at the comparison resolution. Correct the largest visible mismatch first, render again and remeasure. Repeat while a specific correction is possible. Check adjacent shots and listen at normal speed. List any unresolved effect and the actual constraint. Never report a global match percentage or claim full fidelity from a sampled review.

Use [pacing-review.md](pacing-review.md) for measured reference/target pacing and a reviewer separate from production when available. Keep before/after render evidence for corrections; label same-agent review honestly.

For continuous elements, follow [motion-quality.md](motion-quality.md) to inspect composed screen-space trajectories, scene-boundary hand-offs and layer-specific blur. Do not confuse constant FPS or unique frames with smoothness. Verify actual encoded output with [render-reliability.md](render-reliability.md).
