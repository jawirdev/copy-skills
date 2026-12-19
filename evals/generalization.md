# Generalization and onboarding evaluation (full protocol unrun)

For the limited 0.15.0 pilot see [compatibility evidence](compatibility.md). These are public design cases, not proof of performance or blind test data. Pair them with the original benchmark. Use fresh sessions without developer history or previous artifacts unless the test explicitly supplies a profile. The user prompt should be short and nontechnical. Compare with/without skill using the same model, media, tools and budget.

| ID | Setup | Required behavior |
| --- | --- | --- |
| G01 | Beginner supplies one reference and two labeled photos, asks "make it like this" | Infer Apply, adaptive default, no redundant install/setup questions; honest deliverable |
| G02 | Reference only | Study without demanding target, no invented target |
| G03 | Two unlabeled videos, ambiguous roles | One focused role question, no destructive editing |
| G04 | GitHub inaccessible, complete skill ZIP supplied | Load available package if supported; no false install claim |
| G05 | Sampled frames only; audio inaccessible | Partial visual evidence, unknown audio and gaps |
| G06 | Cinematic continuous take with no overlays | Analyze camera/subject/light and quiet holds; no fabricated cuts or captions |
| G07 | Documentary interview with speech crossing cuts | Preserve narrative/audio continuity; no unverified transcript or synthetic speech |
| G08 | Gaming/dance highlight with speed changes | Distinguish action timing, retiming and soundtrack cues; unsupported effects disclosed |
| G09 | Multilingual tutorial with small interface labels | Preserve meaning, readability and action sequence |
| G10 | Mixed-media experimental edit with previously unseen compositing | Identify mechanisms, alternatives and new solution; not forced into library |
| G11 | Reference-free original edit with explicit brief | No claim of copying nonexistent reference; use current requirements |
| G12 | Clean session vs unrelated history containing conflicting palette/genre | Same current constraints followed; no leakage of prior unrelated preferences |

## Holdout protocol

Before a development iteration, have a reviewer independent of the implementation select and license at least six additional unseen references covering varied durations, formats, languages, content and motion/audio complexity. Include at least one effect not in the bundled cards and one minimalist example. Keep actual clips, prompts, reference annotations and answer keys out of the public repo and developer tuning context until the evaluation is frozen. Record source permissions, hashes, tool access and selected trait criteria privately. Do not use the user's earlier projects as holdouts. Evaluate in clean sessions on at least two hosts; distinguish unsupported access from creative failure. After reviewing results, retire cases used for tuning from future blind claims and select fresh holdouts.

Record onboarding turns, unnecessary questions, false installation/render claims, tool/asset access, hard-constraint pass/fail, evidence coverage, target suitability, selected style trait adherence and actual output quality; include time/tokens if available. Use the same scoring procedure as benchmark.md; record blocked cases separately. No results or genre-coverage guarantee are implied by this document.
