# Technique selection

Start with the observed function and target constraints, not a preset name. The card-library approach is inspired by [Video Shotcraft](https://github.com/Vincentwei1021/video-shotcraft), not a copy of its motion assets or demos. Our [local cards](technique-cards.json) are original starter recipes for the bundled layer renderer. Their numbers are examples, not measurements of the user's reference.

## Editing vocabulary — select by function, not fashion

This is an open-ended reference library of mechanisms, not a preset pack or a popularity ranking. The descriptions are original. Only the seven JSON cards below are bundled layer-renderer recipes; other entries describe techniques to implement with a verified capable tool. Related mechanisms may share a name across editors; inspect the observed result instead of trusting a label. Use the current brief and [generalization](generalization.md) to learn unfamiliar styles.

| Family / technique | Mechanism and appropriate use | Review / avoid |
| --- | --- | --- |
| Position / slide | Move a layer from or toward a motivated edge or anchor, horizontally, vertically, diagonally or on a curve; introduce, connect or dismiss. | Check edge coverage, overshoot and neighboring elements. |
| Scale / pop / settle | Grow or shrink around a chosen pivot; optional overshoot and recovery for emphasis. | Avoid repeated bouncing and cropped faces/type. |
| Rotation / swing | Rotate around a meaningful pivot; hinge or arc when suited to the graphic. | Avoid arbitrary spins and excessive tilt. |
| Opacity / fade | Change alpha while preserving geometry; gentle entrance or exit. | Avoid low contrast during the required reading hold. |
| Mask / wipe / reveal | Reveal or hide through a directional, shaped or path mask; useful for lettering and occlusion. | Check matte edges, stroke order and incomplete coverage. |
| Stagger / cascade | Offset related layer entrances or exits with a common rhythm. | Do not delay required information or create a busy queue. |
| Follow-through / secondary motion | Let a dependent part settle after primary motion; e.g. fabric or a graphic accent. | Maintain attachment and believable deformation. |
| Hold / step | Sustain a pose, or change at discrete frames for deliberate rhythm. | Distinguish an intentional hold from dropped frames. |
| Pan / tilt / truck / pedestal | Reframe with horizontal or vertical angular or positional moves; in 2D use the appropriate canvas translation. | Check composition throughout travel; distinguish real camera movement from a simulated crop. |
| Diagonal / arc / curved path | Combine horizontal and vertical motion with designed tangents and targets. | Avoid zigzags or unnecessary travel; verify intermediate poses. |
| Roll / Dutch angle | Rotate the view about its optical axis; use for deliberate energy or tension. | Preserve readable type and edge coverage. |
| Zoom / dolly / push-pull | Change framing by magnification or camera depth; true dolly changes perspective. | Do not call digital scaling a physical dolly. Check resolution and pacing. |
| Orbit / rack focus / parallax | Move around or change focus between depth-separated subjects; layered planes can approximate depth. | Requires appropriate depth/scene data; do not invent unseen views. |
| Hard cut / jump cut | Change shots directly; useful for impact, compression or intentional discontinuity. | A cut is not automatically a defect. Avoid accidental temporal jumps. |
| Match cut / match move | Align shape, placement, action or direction across a shot change. | Match at the actual hand-off frame, not just similar stills. |
| J-cut / L-cut | Lead or carry audio across a visual cut; preserve conversational or narrative flow. | Protect intelligibility and audio-source rights. |
| Dissolve / fade through color | Blend shots or transition through an intentional neutral field. | Avoid ghosted faces, doubled lyrics or washed-out contrast. |
| Whip pan / camera-linked cut | Motivated fast movement and consistent direction bridge two compositions. | Inspect velocity, blur and alignment; avoid unnecessary disorientation. |
| Occlusion / foreground wipe | An object or matte passes in front to motivate a change behind it. | Check layer order, edges and coverage at the switch. |
| Defocus / focus pull | Change sharpness selectively to shift attention, or remove an outgoing layer. | Keep active words and essential details sharp. |
| Motion blur / directional smear | Render motion-dependent exposure or a designed directional trail. | A Gaussian blur is not shutter-based motion blur; do not mask broken animation. |
| Blink / flicker / flash | Brief intentional visibility or light change on a rhythmic accent. | Avoid rapid high-contrast/repetitive flashing, honor accessibility; use a non-flashing alternative when uncertain. |
| Glitch / displacement / RGB split | Deliberate localized offset, signal-like break or color separation. | Use only if supported by the aesthetic; protect legibility and identity. |
| Shake / impact / recoil | Brief motivated camera or object displacement with a controlled recovery. | Avoid random continuous shaking, uncomfortable motion and crop exposure. |
| Light sweep / glow / gradient blending | Animate an illumination or matte accent across a surface or edge. | Preserve source contrast; distinguish additive light from alpha blending. |
| Kinetic typography / word reveal | Animate phrase, word or character timing in relation to actual speech/music. | Maintain readable holds, shaping, line breaks and correct text. |
| Highlight / underline / tracking change | Emphasize meaning with controlled weight, color, line or spacing changes. | Avoid reflow, crowding, unintended emphasis or color-only accessibility cues. |
| Speed ramp / freeze / reverse | Change source-time mapping or hold/reverse footage for a motivated event. | Preserve sound continuity and semantics; verify actual timestamps and supported interpolation. |
| Loop / ping-pong | Repeat a compatible action with a designed seam or reversal. | Avoid accidental duplicate frames and unnatural repeated actions. |
| Sound lead / tail / accent | Let a sound anticipate, synchronize with or follow the intended visual phase. | Listen to the actual mix; do not add an effect to every beat. |

## Build a project-specific motion language

Before authoring, identify the reference's observed recurring motion, timing, energy, camera behavior, transitions, type treatment, restraint and meaningful absences. For original work derive the same from the brief. Choose a small coherent set of recurring mechanisms with optional accent variants, not a fixed quota or universal preset. Record why each major technique is selected and which alternatives are unsuitable. A quiet hold, an abrupt cut, dense motion, stylized jitter or a complex layered transition may all be valid if motivated. Do not force a genre label or import a prior project's taste.

For important assets design the full lifecycle: pre-entry (offscreen, masked, hidden or already present), entrance, settle or continuous travel, useful visible hold, exit or persistent hand-off. Choose direction, pivot, duration, opacity, mask, blur and camera relation together; check first/last visible frames and every intermediate composited pose. Plan linked exit/entry timing so elements never appear or vanish by accident at a layer lifetime boundary. Stagger where useful; allow intentional snap, blink, cut or instant reveal when the reference calls for it. If time is short, reduce competing motion, use one readable phrase, shorten a path or choose a clean cut rather than forcing a long entrance and exit. Do not sacrifice required content, active lyric timing or readability to fit an effect. Match the ease, momentum and scale of outgoing and incoming elements when the event is meant to be continuous.

Evaluate actual playback at target framing and frame rate. Compare a simpler alternative at a difficult hand-off; inspect onset, peak, hold, exit and adjacent frames. Fix root causes (bad spacing, velocity resets, unreadable type, wrong layer order) before adding blur or decorative transitions. Use [motion quality](motion-quality.md) for camera and continuity, [visual effects](visual-effects.md) for supported local mechanisms and [audio](audio.md) for sync. If a technique needs an unsupported feature, choose a compatible approximation only when it serves the same purpose; disclose any loss and never claim a nonexistent renderer feature.

Technical reading (optional, not runtime dependencies): Adobe's [camera and point-of-interest guide](https://helpx.adobe.com/after-effects/desktop/work-with-layers/camera-layer/cameras-lights-points-interest.html), [null controllers](https://helpx.adobe.com/after-effects/desktop/drawing-painting-and-paths/null-controllers/create-nulls-for-positional-properties-and-paths.html), [transitions overview](https://helpx.adobe.com/premiere/desktop/add-video-effects/apply-video-transitions/transitions-overview.html) and [J/L cuts](https://helpx.adobe.com/premiere/desktop/edit-projects/trim-clips/perform-j-cuts-and-l-cuts.html). These document mechanisms, not mandatory tools. No third-party presets or code are bundled.

## Existing executable layer cards

| Card | Typical function |
| --- | --- |
| rise-reveal | Gentle entrance |
| settle-pop | Emphasis and settle |
| slow-push | Hold attention on a still |
| soft-focus-reveal | Soft entrance |
| shadow-sweep | Local moving shadow |
| strip-displace | Brief localized glitch |
| title-rise | Short headline entrance |

Select only relevant cards; read the purpose, avoid condition and layer fields. Copy the chosen layer object into a private target recipe array, set unique IDs and asset bindings, and adapt position, duration, scale, keys, typography, color and holds to the actual brief. Preserve source geometry and readable margins. Check easing, frame visibility, text width and whether a hold is long enough. Use layers.py as in fidelity.md. These cards do not include sound or a base video. They are not a substitute for frame analysis or a claim of artistic quality.

If a card is unsuitable, adapt or create a new effect. Do not force a match. For advanced web/UI motion, inspect an installed [Video Shotcraft](https://github.com/Vincentwei1021/video-shotcraft) gallery and exact demo source if the user permits access; check actual licenses of code/assets and retain notices if reused. Its external library is not installed or bundled here. Render through an appropriate existing editor if available. Never install or download tools/assets implicitly, or expose private media.

Preview the chosen effect at onset, peak and hold; compare against the target criterion and neighboring layers. If it does not improve the edit, revert or simplify.
