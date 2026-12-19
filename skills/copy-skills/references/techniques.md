# Technique selection

Start with the observed function and target constraints, not a preset name. The card-library approach is inspired by [Video Shotcraft](https://github.com/Vincentwei1021/video-shotcraft), not a copy of its motion assets or demos. Our [local cards](technique-cards.json) are original starter recipes for the bundled layer renderer. Their numbers are examples, not measurements of the user's reference.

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
