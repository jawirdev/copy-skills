<p align="center">
  <img src="docs/assets/hero.svg" width="900" alt="Copy Skills — Learn the edit. Tell your own story." />
</p>

<h1 align="center">Copy Skills</h1>

<p align="center">
  <a href="skills/copy-skills/version.json"><code>v0.16.4 · development</code></a> &nbsp;·&nbsp;
  <a href="LICENSE">MIT</a> &nbsp;·&nbsp;
  <a href="https://agentskills.io/specification">Agent Skills</a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="docs/README.md">Documentation</a> ·
  <a href="skills/copy-skills/SKILL.md">SKILL.md</a> ·
  <a href="README.id.md">Bahasa Indonesia</a>
</p>

---

Copy Skills is a portable AI skill that studies how a video is edited and adapts its techniques to new footage, photos, or motion graphics. It preserves the creative intent of a reference without forcing the same assets, soundtrack, or shot structure.

> [!IMPORTANT]
> **Development build, not a cleared release.** The v0.16.1 security, distribution and independent blind-test holds still apply. Review the [security findings](evals/technical-security.md), [environment readiness](evals/environment-readiness.md) and [release checklist](evals/release-checklist.md) before deployment or untrusted media use.

## Quick start

Give a file-aware AI assistant the [complete skill folder](skills/copy-skills) (or its repository link if it can read it), and attach your media. A repository link is not a persistent installation.

> Use Copy Skills. Video A is the editing-style reference, video B is the audio source, and the remaining images are assets and visual references. Adapt the edit to the brief and verify the rendered result.

For reference-only analysis, just attach one video and ask for a reusable style profile.

### Optional installation

With the [Agent Skills CLI](https://github.com/vercel-labs/skills) (Node.js and npm required):

```sh
npx skills add jawirdev/copy-skills --skill copy-skills
```

For manual use, copy the entire `skills/copy-skills/` folder into your agent's documented skill location. If GitHub is unavailable, [download the repository ZIP](https://github.com/jawirdev/copy-skills/archive/refs/heads/main.zip). Read the [start guide](skills/copy-skills/references/start.md) and [compatibility evidence](evals/compatibility.md). Install or execute only a reviewed revision; the full workflow requires actual media and tool access.

## How it works

<p align="center"><img src="docs/assets/workflow.svg" width="820" alt="Study reference evidence, adapt a style profile to the target brief, then render and verify the result." /></p>

| Mode | What you get |
| --- | --- |
| Study | Time-coded evidence and a reusable `style.json`, when timing is available |
| Apply | An adapted timeline, preview or final render, depending on host capabilities |
| Compare | Separate observations and selected techniques per reference |
| Original | An edit or plan based on your brief, without claiming a reference match |
| Review | Discrepancies, supported corrections and verification of the output |

## Editing capabilities

| Area | Approach |
| --- | --- |
| Visual language | Composition, typography, color, effects and asset design |
| Motion and pacing | Camera movement, layer continuity, easing, independent audio and shot boundaries |
| Audio | Beat and cue estimates, explicit timing checks and local finishing |
| Adaptation | Faithful, adaptive (default), or creative treatment of a new brief |
| Production | Local 2D helpers and optional reviewed Remotion or HyperFrames projects |
| Quality | Frame-grid checks, render recovery and visual/audio review where accessible |

The bundled tools are not a video generation model or a full 3D editor. External renderers require compatible, already-installed tools and explicit approval. No house art style is imposed. Cross-agent quality and visual improvements have not been independently validated.

## Repository map

```text
copy-skills/
├── skills/copy-skills/    # Portable, self-contained skill
│   ├── SKILL.md           # AI entry point and routing
│   ├── references/       # Guides and example profiles
│   ├── scripts/          # Optional local helpers
│   ├── agents/           # Agent configuration
│   └── version.json      # Version manifest
├── docs/                 # Human navigation and detailed guides
├── evals/                # Evidence, evaluation plans and release gates
├── tests/                # Regression and portability checks
└── .github/workflows/    # CI
```

**For AI:** begin with [SKILL.md](skills/copy-skills/SKILL.md), follow only the relevant references, and keep the complete skill folder together. The [documentation index](docs/README.md) maps tasks to guides. Repository maintenance agents should also read [AGENTS.md](AGENTS.md).

## Documentation

| Start here | Details |
| --- | --- |
| [User guide](docs/guide.md) | Installation, examples, helper commands and limitations |
| [Panduan Indonesia](docs/guide.id.md) | Full Indonesian documentation |
| [Updates](skills/copy-skills/references/updates.md) | Explicit version checks and offline operation |
| [Evaluation and compatibility](evals/README.md) | Test evidence, limitations and proposed behavior cases |
| [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) | Development workflow and version history |

Keep private footage, transcripts, profiles and project outputs out of public contributions. Use assets you have permission to reuse.

---

## Creator

<p align="center">
  <img src="docs/assets/sketch-cat.webp" width="180" alt="Charcoal sketch of a sleeping cat beside a stack of books." />
</p>

<p align="center">
  <a href="https://www.instagram.com/raka_budi_s/"><img src="docs/assets/instagram.svg" width="190" alt="Instagram @raka_budi_s" /></a>
  <a href="https://www.tiktok.com/@jawirdesigner"><img src="docs/assets/tiktok.svg" width="190" alt="TikTok @jawirdesigner" /></a>
</p>

<p align="center"><a href="https://www.instagram.com/raka_budi_s/">Instagram</a> · <a href="https://www.tiktok.com/@jawirdesigner">TikTok</a></p>

<p align="center">Built by <a href="https://github.com/jawirdev">jawirdev</a> · <a href="LICENSE">MIT license</a></p>
