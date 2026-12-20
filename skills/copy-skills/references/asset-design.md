# Asset adaptation and reconstruction

Treat supplied assets as source material, not mandatory flattened pixels. Make design decisions from this project's brief, reference and assets, never from unrelated prior chats. Default to preserving original content while improving its presentation. Do not rebuild everything merely because recreation is possible.

## Classify each important asset

| Asset | Default decision | Boundary |
| --- | --- | --- |
| Real photo, portrait, footage, recorded performance | Preserve original pixels/content; use non-destructive crop, fit, framing, grade and separate overlays as appropriate | No face/identity replacement, invented detail, generative redrawing or deceptive alteration without explicit user authorization |
| Product photo, official logo, brand mark | Preserve identity, proportions and required brand rules; use supplied high-quality originals | Do not redesign the actual product/mark without authorization |
| Actual screenshot, data chart, document, recorded UI | Preserve factual content; use original if presented as evidence | Rebuild as an illustrative graphic only when appropriate; preserve verified text, values, functions and state; distinguish mockup from actual screen |
| Simple card, badge, title, icon, arrow, generic shape, decorative background | Keep if suitable; otherwise clean up, vectorize/rebuild or separate into editable layers | Preserve intended meaning and user-specified visual constraints |
| Mixed photo + graphic layout | Separate or reconstruct only design components; composite original photo | Do not regenerate the entire composite and distort its subject |

Ask for permission only when a change would alter protected content or a material constraint is unclear; otherwise use delegated creative freedom for non-destructive design refinement. If uncertain whether an element is factual evidence or decoration, preserve it and improve surrounding presentation. Never imply a mockup is an authentic screenshot or recovered detail is verified.

## Choose the least destructive useful change

Inspect legibility, resolution, silhouette, proportions, margins, hierarchy, color compatibility, compositing edges, animation readiness and how the asset behaves at the target size. Decide keep / refine / rebuild design component / replace with authorized alternative. Prefer the original if adequate. Use source text and brand tokens when known; do not invent prices, interface states, logos or required wording. Recreate a flattened graphic as separate shapes, text and original image layers only when that improves readability, editability or motion. A genuine photo can sit inside a newly built card with separate title, frame and light effect.

Build a short proof or side-by-side at target size when feasible. Compare content accuracy, identity, readability, visual quality, reference compatibility and animation behavior. Revert a redesign that is worse. Preserve source files, use new output paths, and briefly log material asset decisions, provenance and actual modifications. No external asset generation or upload unless permitted. If reconstruction is infeasible, use the best supported original presentation.

For new visual assets or material visual redesign, see [visual companions](visual-companions.md) for brief-specific direction, optional external guidance and asset quality review. Preserve any requested aesthetic rather than imposing a preferred style.

## Implementation

For simple 2D cards, circles, polygons, gradients, labels and highlights, use [visual-effects.md](visual-effects.md) and layers.py. For complex SVG, UI, 3D or other designs, use a suitable installed editor/renderer with actual capability and appropriate asset rights. Generated design layers are not a requirement; avoid adding decorative effects to minimalist footage.

For raster close-ups, compare source crop pixels to peak target placement using [typography-review.md](typography-review.md) and scripts/asset_quality.py. Sampling ratios are review evidence, not a reason to redraw real photos. Prefer vector or larger authored graphics for generated design elements.
