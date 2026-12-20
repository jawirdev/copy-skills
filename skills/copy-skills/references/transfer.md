# From observed events to a fresh edit

Use [example.json](example.json) for structure. Its numbers are fictional. Save the source evidence separately from the portable profile. A profile carries style between projects without assuming the model retains memories.

## Profile v1

Use integer milliseconds. Supply version 1, positive duration_ms, a rules object and a nonempty events list. Keep rules specific to the reference. Cover rhythm, composition, type, color, motion, transitions and audio. For each include evidence times, measured ranges or estimates, confidence and relevant exceptions where possible. Use null for an unknown. Avoid private content.

Give each event a unique id, a generic role, start_ms, exclusive end_ms and timing. Use scale to stretch both endpoints with the target duration. Use fixed to map the start proportionally and preserve the original duration, e.g. for a short pop. Set min_ms for minimum readable holds. Use cue_offset_ms for a sound relative to that event's start. Preserve this signed offset in milliseconds. Model additional sounds separately. Use overlapping events for layers.

For example, at double duration a reveal at 1200 ms moves to 2400 ms. A sound 40 ms early lands at 2360 ms. A fixed 240 ms entrance stays 240 ms. When the target music changes, review the new downbeat and manually re-anchor events. Do not stretch speech to satisfy a ratio.

## Apply

Run these examples from the skill directory with private project paths. The projection writes a new target plan. Use cue_offset_ms in the source profile. Absolute cue_ms belongs to the projected plan and must be recalculated after retiming. A fixed hold can create a gap or overlap. Check coverage before passing base shots to preview.

~~~sh
python3 scripts/retime.py style.json 12000 plan.json
python3 scripts/roughcut.py plan.json preview.mp4 first.png second.mp4 third.jpg --width 720 --height 1280 --fps 30
~~~

Supply one square-pixel SDR clip or still per contiguous S-prefixed event in timeline order. Each shot starts at its source beginning. FFmpeg/libx264 fits with black padding and holds the last frame as needed. Preview rounds shared boundaries to nearest frames with ties to even. Check the actual grid duration before mixing. See [render limits](render-reliability.md).

For changes in format, shot structure or assets see [adaptation](adaptation.md). The source profile is evidence, not a mandatory template. Its optional intent, priority and alternatives may guide selection; do not treat inferred functions as measured facts. Keep source and target plans separate. Adaptive is the default; faithful and creative modes are available when requested.

- Map source function to target content. A reveal can become a new product detail or a new portrait. Keep the relative order of attention. Recompose for the target frame. Use target copy, imagery, identities, licensed fonts and sound. Carry over source assets only when supplied for reuse or authorized.
- Translate values into editor controls. Convert normalized positions to target pixels, match visible type height, set key poses and easing approximations and align the sound anchor. Resolve absent target material explicitly. For stills, preserve facial and object geometry.
- Use the projected plan as a first pass. If a fixed event overflows, a word becomes unreadable or a cue falls outside the cut, redesign the affected section. Reduce repetitions, reserve reading time or move the anchor. Preserve the source profile. Keep one continuous base track and label intentional overlays. When shot count, content or required hold lengths change, construct a new target shot list and optionally use `scripts/fit_holds.py` as documented in adaptation.md. Rebuild affected overlay and sound anchors instead of reusing their original offsets blindly.
- When rendering, use the target frame grid for pictures and the actual audio clock for sounds. Record rounding. Inspect the output with the same methods used on the reference. Compare shot length, type visibility, spacing, peak motion and audio offsets with evidence in a small table. Name departures required by the new brief. Never give a fabricated similarity percentage.
