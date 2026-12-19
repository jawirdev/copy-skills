# Editable graphics and layer effects

The optional local layer renderer now supports generated 2D graphic layers, built from Pillow drawing primitives and NumPy gradients rather than a new rendering engine. It does not redraw original photos or infer missing content. Read [asset-design.md](asset-design.md) before rebuilding supplied design components.

A graphic layer replaces the asset binding with a graphic object. Supported kinds: rect, ellipse, polygon. Set aspect (width/height, .0625–16), exactly one fill (#RRGGBB or #RRGGBBAA) or gradient ({from,to,axis: x or y}), optional rect radius (fraction of shorter edge, 0–.5), optional stroke and stroke_width (fraction of shorter edge, .001–.1). Polygon points are normalized [x,y] pairs. Shapes are rasterized at up to 1024 pixels on the long side and resized to target pose; use a vector-capable editor if larger or more complex output is required.

Copy [graphic-layers.json](graphic-layers.json) to a private work area. It is an illustrative recipe, not a design template to impose on users. Render on a compatible prepared base (see fidelity.md):

~~~sh
python3 scripts/layers.py base.mp4 graphic-layers.json graphics.mp4
~~~

For actual photos, bind the original image separately. For a frame with a different aspect, specify fit: contain to retain all source pixels within the framed area; cover remains the legacy default and crops. Do not crop important subject matter; inspect the actual result. Use separate text layers and local font files, do not rasterize required text into an invented picture. Stack graphic and photo layers back to front; this tool does not group transforms or automatically lay out content.

New keyframe fields: reveal (0–1) is a local left-to-right rectangular reveal; shine (-1–2) moves a soft diagonal white highlight across a layer, with optional shine_strength (0–1) and shine_width (.01–.5). The highlight preserves original alpha. Reveal and shine are applied before rotation, strip displacement, blur and glow. Use matching keys in every pose. New layer easings: ease_in (cubic), ease_out (cubic), step (hold until next key); existing linear and smooth remain compatible. Use explicit key poses for overshoot; not a spring solver or arbitrary bezier editor. Keep light effects subtle and justified.

Check each visual element and its neighbors at onset, peak, hold and exit, then inspect the encoded MP4. For complex vector path animation, masks, 3D, tracking, speed ramps or true motion blur, choose an appropriate external engine; see [external-renderers.md](external-renderers.md) for the optional local bridge. No external engine is installed by this skill. This module expands 2D rendering, not general video generation.

## Authored path and directional reveal

Existing reveal defaults to left-to-right; optionally set layer-level reveal_direction to left, right, top or bottom, meaning the edge from which the reveal starts. Add reveal_path and matching path_progress (0–1) keys to a layer to expose existing alpha through a cumulative brush mask. Example layer fragment:

~~~json
{"reveal_path":{"width":0.08,"strokes":[[[0.1,0.2],[0.4,0.2]],[[0.6,0.8],[0.9,0.8]]]},
"keys":[{"ms":0,"height":0.25,"path_progress":0},{"ms":800,"height":0.25,"path_progress":1}]}
~~~

Coordinates are normalized to the fitted local layer, width is relative to its shorter dimension, and ordered strokes remain disconnected at pen lifts. Progress follows cumulative path length in layer pixels, not a font's recovered stroke data. At 1 only the authored brush coverage is revealed; inspect remaining ink, do not silently force all alpha visible. Mask multiplies original alpha, before rotation and blur. No SVG execution, automatic glyph segmentation or arbitrary compositing graph. For complex typography and masks use a native typesetting/editor or external renderer. The square interior border erosion is now computed with two separable sliding sums, with zero exterior padding; this avoids the former large-kernel minimum filter. Existing fill, shape and default reveal are compatible; border pixels near edges may improve or change.
