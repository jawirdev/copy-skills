# Typography and local reveal fidelity

Use only the relevant checks. Match a type role rather than blindly choosing a font from the reference or inventing an exact name. First prefer confirmed metadata or licensed supplied fonts. Keep required wording intact.

If the supplied or local font pool does not provide an adequate match, use [font discovery](font-discovery.md) before accepting a weak substitute. Candidate acquisition and visual comparison are distinct; neither a catalogue listing nor the best local rank proves fidelity.

## Compare several clean specimens

Use 2–6 different, correctly transcribed words or short lines of the same role, avoiding motion blur, overlaid ink, cut-off glyphs, and mixed font faces. Use the optional local multi-sample helper when exact identification is unknown. Create a private manifest; paths may be relative to the manifest. Example values are fictional:

~~~json
{"fonts":["bold.ttf","alternate.otf"],"samples":[
  {"id":"one","path":"reference.mp4","frame":18,"text":"Orbit","box":[20,30,320,90],"threshold":128},
  {"id":"two","path":"another-frame.png","text":"Wave","box":[20,30,320,90],"threshold":128}
]}
~~~

~~~sh
python3 scripts/font_review.py type-samples.json type-report.json
~~~

The helper uses the existing single-line mask metric with equal ink height and no horizontal stretching. It rejects crops with foreground touching an edge, insufficient ink or failed isolation across threshold ±20. It ranks up to 16 static local TTF/OTF candidates by mean of per-sample median distances across thresholds. It reports each sample's tracking trial, width difference, leader agreement and runner-up gap. Each tracking trial is independent, not a fitted shared kerning model. Repeated strings or fewer than two accepted distinct strings yield insufficient evidence, even if a provisional ranking is present. Inspect the actual specimen sheets from match_font.py and check letter shapes, stroke weight, baseline, spacing, glyph coverage and legibility. Poor separation, inconsistent leaders or missing glyphs mean more evidence is needed. Even consistent leaders are approximations, not proof of exact font identity. Do not invent a similarity percentage or claim OCR. Use a capable native shaping/typesetting engine for complex scripts, variable axes, contextual ligatures, bidirectional text or fine kerning. Pillow's font length and bounding box are distinct; see https://pillow.readthedocs.io/en/stable/reference/ImageFont.html.

## Animate text without changing layout accidentally

Choose word, line, glyph, mask or path animation based on the reference, not by default. Establish the final stable layout first, then animate independently around that layout. Preserve shaped runs, kerning and baseline; do not split ligatures or combining characters blindly. For per-word/line/glyph movement use separately measured layers or a suitable editor's native text animation and layout APIs; avoid re-centering the entire block as letters appear. For a handwriting effect, explicitly trace the intended pen trajectory and pen lifts from appropriate evidence, or author a suitable new trajectory. Do not infer a unique stroke order from a still outline. A moving rectangular wipe is not authentic handwriting.

The bundled layers renderer now supports directional reveal and a declarative multi-stroke brush mask. See [visual-effects.md](visual-effects.md) for usage. It reveals existing ink along authored paths; it does not recover vector strokes from arbitrary fonts. Verify final coverage against the original alpha mask, readable hold after reveal, overlap and pen-lift separation, and compare at normal playback speed. If paths reveal neighboring letters too early or miss ink at completion, use separate masks or a capable vector renderer instead. Do not enlarge a brush solely to hide a poor trajectory. Preserve intentional partial reveals. Check the final encoded frames, not just the editable scene.

## Time text independently of visual scenes

For speech, quotes, subtitles and lyrics, identify actual spoken/sung wording and timing before authoring. Maintain separate text cue intervals and visual scene intervals on one clock. Multiple text groups can share a scene; avoid a mandatory asset replacement or camera move at every cue. Select progressive reveal, phrase replacement, highlight or a stable block as appropriate; budget fully legible hold as well as animation duration. Keep current words sharp; outgoing blur/fade is optional only if it does not obscure or compete with active text. When speech outpaces comfortable reading, simplify layout and effects before sacrificing content; disclose impossible timing constraints. See [independent visual pacing](pacing-review.md#independent-visual-pacing-for-speech-lyrics-and-dense-audio). Review normal-speed playback with actual audio.

## Check raster quality at peak zoom

For important raster layers calculate the actual oriented source crop, largest displayed size and zoom. Use the optional sampling helper:

~~~sh
python3 scripts/asset_quality.py photo.png --crop 0 0 512 512 --target 1024 1024 --zoom 1.5
~~~

A 3x enlargement on each axis is a review candidate, not automatic failure; some styles deliberately use soft or pixelated images. Supply target size *before* the specified additional zoom; if size already includes zoom, leave it at 1. For generated raster graphics, recreate at appropriate resolution or use vector rendering; for original photos and footage, prefer higher-resolution authorized originals, reframe or reduce zoom rather than hallucinate detail. Evaluate at final output size. Keep authentic content unchanged.
