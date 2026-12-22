# Font discovery and selection

Use this guide when the typography matters to the brief and a suitable, authorized face has not been established. This is a decision aid, not a font engine, closed catalogue, fixed search order, or mandatory exhaustive checklist. Use the host's own visual reasoning, search and available tools. Prefer the best supported match, not a familiar default or the first free result. Do not require research when an exact authorized font is already supplied or the user's original typography choice is clear.

## Identify the actual type role

- First inspect confirmed project metadata or supplied font files where available. Separate headline, captions, lyrics, labels, handwritten lettering and other roles. Do not infer a font name from mood alone.
- Inspect several sharp, unobstructed specimens at source size. Note distinctive glyphs (for example single/double-storey a or g, R leg, numeral 1/4, terminals), width, x-height, proportions, contrast, stroke ends, weight, slant and punctuation. Distinguish the underlying face from tracking, kerning, deformation, masks, outlines, texture, camera, glow and other effects. A reference may use lettering rather than a reusable font.
- Search for the original family, version, weight, width and style when evidence supports a hypothesis. Include the required script/language and any relevant alternate glyphs. Preserve exact required wording and script; do not make the user change copy to fit a font.
- Do not equate type classification or a recognition-service suggestion with exact identification. Treat search results as candidates and document uncertainty.

## Discover candidates adaptively

1. Inspect authorized supplied/project fonts and locally available faces. If evidence establishes a close match, avoid needless research.
2. If the local candidates are weak, and public lookup is permitted, search for the likely original by its name and distinctive features. Inspect the designer's or foundry's official specimens, font metadata and licensing. Free/open fonts are a useful starting point when cost is unspecified, but a legal exact match may be paid, subscription-bound, custom, or unavailable.
3. Use whichever catalogues below fit the type role. Search outside this list using the host's independent web/image/metadata lookup: font identification articles, specialist foundries, script-specific communities, official repositories, historical type archives, type designer portfolios and credible recommendations. Follow leads back to primary sources; search by multiple distinct glyph clues, weight/width and script instead of repeating broad queries.
4. If results remain poor, revise the hypothesis (wrong weight, condensed version, alternate glyph, texture added in post, custom lettering, mixed fonts) and diversify candidate families/sources. Test several materially different candidates where feasible. No source count or similarity percentage can substitute for inspection. Do not stop merely because the listed catalogues have been exhausted.
5. Continue proportionately to the importance of the typography, the remaining visual difference, user constraints, access, time and resource budget. Stop when a candidate meets the required visual intent, the user directs a stop, further attempts are unlikely to improve it, or a real permission/tool/budget blocker remains. State the residual difference and what was actually checked; never present an arbitrary fallback as an exact match.

### Open and free starting points (not exhaustive)

These sources are discovery leads, not an endorsement of every file, blanket license, permanent availability or permission to install. Prefer original releases and check the exact family/variant license at acquisition.

| Source | Useful for |
| --- | --- |
| [Google Fonts](https://fonts.google.com/) | Broad multilingual families, standard and variable styles, previews |
| [Google Fonts upstream](https://github.com/google/fonts) | Font files, family metadata and license files; retrieve only selected families, not the whole repository |
| [Noto](https://fonts.google.com/noto) and [Noto projects](https://github.com/notofonts) | Script coverage and multilingual fallback; check the actual required glyphs and visual fit |
| [Fontshare](https://www.fontshare.com/) | Contemporary editorial and display faces; check OFL versus ITF Free Font License |
| [Font Library](https://fontlibrary.org/) | Libre/open font catalogue; license varies by family |
| [Open Foundry](https://open-foundry.com/) | Curated open-source type |
| [The League of Moveable Type](https://www.theleagueofmoveabletype.com/) | Open-source independent typefaces |
| [Use & Modify](https://usemodify.com/) | Curated alternative and experimental faces |
| [Velvetyne's libre foundry directory](https://gitlab.com/velvetyne/velvetyne-libre-friends/-/tree/main) | Leads to independent experimental foundries and collections beyond mainstream libraries |
| [Font Squirrel](https://www.fontsquirrel.com/) | Curated free fonts; check actual use and redistribution terms |
| [DaFont](https://www.dafont.com/) | Decorative, handwriting and niche faces; many entries are personal-use-only |
| [FontSpace](https://www.fontspace.com/) | Display and handwriting discovery; check individual license |
| [Fontesk](https://fontesk.com/) | Independent free font leads; verify license and original author |

Recognition and commercial leads: [WhatTheFont / MyFonts](https://www.myfonts.com/pages/whatthefont) and [Font Squirrel Matcherator](https://www.fontsquirrel.com/matcherator) may propose candidates, not establish identity or free use. Use a local method first where privacy matters. A public text search based on generic visual attributes is different from uploading a user's image or revealing private words. Never send reference crops, screenshots, transcripts or private project details to a third-party service without explicit authorization for that transfer. No automatic account creation, paid purchase, subscription, service calls or installation. If the desired face requires a license or an unavailable user entitlement, explain the choice and obtain authorization or look for legal alternatives.

## Acquire only what is needed

- Verify the original source, designer/foundry, exact family/variant and license text. Free download does not mean open-source, commercial use, modification, embedding or redistribution. Distinguish rendering a video from sharing font binaries in an editable project. Check reserved names and modification conditions where relevant. Never use unauthorized mirrors, pirated fonts or an inaccessible paywalled file.
- Public browsing may be used when permitted. Obtain a selected font file only when the host and user authorize that download and local use. Do not install system-wide, execute an installer, run font-provided scripts, or add package dependencies automatically. Use trusted direct font binaries or vetted archives from the original source; inspect archive paths and sizes before extraction, reject unexpected executables, links and nested archives. Keep fonts in a private scoped project directory; use a patched parser/renderer and isolation for unfamiliar files. Do not treat a file extension alone as proof of safety.
- Record the actual source URL, family/style/version if available, license, permitted use and local file identity in private project notes. Preserve license notices when required. Do not commit font binaries or private specimens to this repository. Do not re-download or install the entire catalogue. Avoid unnecessary network or repeated downloads; reuse only the same authorized local font bytes.

## Compare and decide

- Use [typography review](typography-review.md) and [fidelity](fidelity.md) with the same verified strings, matching actual height, weight, layout and tracking. Compare distinctive glyphs, line width, spacing, overall silhouette and legibility at delivery scale. Do not distort a poor candidate to fake a match. Do not treat nearest rank as a good match when all candidates are poor.
- Use scripts/match_font.py for a single clean specimen and scripts/font_review.py for distinct specimens of one role, when available. The multi-sample helper ranks 2–16 static local TTF/OTF faces and 2–6 specimens; these are helper limits, not a cap on discovery. Narrow candidates visually or compare manageable batches using equivalent crops and settings; do not compare unrelated scores. The bundled helper does not search online, identify exact fonts, resolve variable axes or validate complex shaping. For variable fonts use a suitable host/editor with the relevant axes, or a lawfully obtained static instance; do not silently use the default axis. Verify shaping, accents, ligatures, combining marks, language, direction, numerals and fallback glyphs. Use a capable editor for complex scripts.
- A stronger candidate can replace a weaker one before finalizing layout. Recheck line breaks, baseline, bounding boxes, anchor points, animation trajectories, readability and text/audio timing after replacement. Verify actual rendered frames and normal playback, including text motion; do not claim verification if inaccessible.
- If no adequate legal candidate remains, consider separately authored lettering for the actual phrase (where permitted), reconstructing the observed treatment with original paths or effects, or clearly labelled approximation. Do not pretend custom lettering is an identified font or manufacture a complete family unless specifically needed and feasible. For an exact-font hard requirement that cannot be met, ask for the licensed original or report the blocker instead of silently substituting. For delegated adaptive work, make the best evidenced feasible choice and disclose material differences. Preserve offline and limited-host fallbacks.

The agent owns the creative choice and is responsible for the quality of the actual result. Source lists and numeric comparisons support judgment; they do not replace it.
