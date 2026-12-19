# Start with any supported host

The user can send all inputs at once. Do not require installation for a host that can read and follow this skill package in-session. A repository URL is an invitation to read the actual files, not proof of installation or a license to run unrelated commands. If installed already, load this skill normally. If the host cannot fetch a repo, use the complete supplied skill folder or extract a supplied ZIP if supported. If essential files are unavailable, say which; never pretend to use the full package.

## Version check

Follow [updates.md](updates.md) once per new project when permitted. Do not turn the check into a setup question or a blocking step. If this is a continuing project, preserve its chosen revision and existing artifacts unless the user requests migration.

## Infer the task

| Inputs and intent | Route |
| --- | --- |
| Reference only, analysis requested or no target | Study |
| Reference/profile + target assets or brief | Apply; render only if requested and possible |
| Multiple references, comparison requested | Compare separately; combine selected traits only if requested |
| Reference/profile + draft explicitly for correction | Review |
| Target + request to create from scratch, no reference | Original edit based on current brief; no style-match claim |
| Link alone, no request or media | Offer one short usage example and ask what the user wants |

When filenames and wording identify roles, proceed. If two videos could both be the reference or the target, ask one question about roles before editing. Do not ask for technical terms, keyframes, exact font, software, dimensions or duration if these are delegated and inferable. If a reference alone is requested for study, do not demand target assets. If user wants an edit but supplies no usable target and no authorized way to create one, ask for that missing asset or offer an explicitly labelled plan. Default to adaptive mode, use target format if specified; otherwise derive reasonable defaults from current assets and intended use, state material assumptions and preserve originals. Avoid generic defaults when they conflict with evidence.

## Check capabilities for this job

Inspect what is actually accessible, not the host's advertised product tier. Check reference and target media separately: original frames or sampled stills, timestamps, audio listening/waveform access, file read/write, command execution and editor/render/export. If local execution is available, optionally run from the skill folder:

~~~sh
python3 scripts/doctor.py
~~~

Use the available Python 3.9+ launcher (e.g. `py -3` on Windows). Quote paths. Write project files outside the package. Save plans as UTF-8 JSON. The bundled readers accept a UTF-8 BOM. Keep external engine props BOM-free.

Check `meets_minimum` and `missing_for` per task. An empty list only means the names were found. Imports, codecs, filters, fonts and output permissions still need verification. Planning with retime.py and fit_holds.py needs only Python. Without Python, use host tools or an editable timeline. Test the chosen tool on actual permitted inputs when needed. No API keys or cloud accounts are required by bundled local helpers. Do not automatically install dependencies, download models or send files to external tools; explain optional setup only if necessary and ask for consent when required.

| Actual available access | Honest deliverable |
| --- | --- |
| Original video/audio plus execution and capable editor | Analysis, target edit and verified render as requested |
| Original media with no renderer | Evidence-based analysis and an implementation plan or supported editable project |
| Sampled frames with timestamps only | Partial visual analysis; mark missing frames/audio and avoid exact sync claims |
| Audio only | Map supported cues. Mark visual style unknown. Plan or create authorized original visuals. |
| Damaged or low-resolution input | Use readable intervals. Mark gaps and avoid inferring detail from upscaling. |
| Text brief only | Plan or make an original edit with authorized generated elements if requested and feasible. No reference claims. |
| No readable skill files | Explain missing access, request the package or continue without claiming Copy Skills was loaded |

For multilingual text verify glyphs, direction, shaping and reading time at target size. If the available font or engine fails, use a supported substitute or supply editable copy and flag the unverified layout. Preserve wording unless changes are authorized.

Return the requested result first in plain language, with technical detail or files when useful. Report actual capabilities and coverage, important assumptions, limitations and the next action only if blocked. Keep the output useful to a beginner while retaining time-coded evidence and editable artifacts for professional users. Never claim a rendered MP4 when only a plan exists.
