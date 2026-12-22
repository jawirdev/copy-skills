# Repository maintenance

These instructions apply to working on this repository, not to video-editing projects. For editing tasks, the canonical entry point is [skills/copy-skills/SKILL.md](skills/copy-skills/SKILL.md).

## Orient before changing files

- [Documentation index](docs/README.md) maps tasks to the relevant guides; open only what is needed.
- [Architecture](evals/architecture.md) and [CONTRIBUTING.md](CONTRIBUTING.md) describe boundaries and affected tests.
- [Release checklist](evals/release-checklist.md) and [security findings](evals/technical-security.md) govern readiness. Existing feature freeze, distribution and independent blind-test holds remain.

## Preserve contracts

- Keep the portable `skills/copy-skills/` package self-contained. Do not move or rename its public paths or change CLI arguments, profile schemas, version manifests or agent metadata as part of cosmetic documentation work.
- Keep executable helpers in `scripts/`, task-specific guidance and JSON examples in `references/`, and evaluation evidence outside the installed package.
- Repository branding in `docs/assets/` is presentation only, not a fixed visual style for edits.
- Never commit private footage, audio, transcripts, project outputs, private profiles or credentials. Use permitted synthetic fixtures. Do not install or execute unreviewed external tools automatically.

## Check and report

Follow the focused PR process in CONTRIBUTING.md. For relevant changes, run the documented test suite in a reviewed environment:

```sh
python -B -m unittest discover -s tests -v
```

Check local documentation links and the skill contract when changing navigation. Report actual test results, skipped or blocked checks, and remaining limitations. A passing CI run does not establish visual fidelity, cross-agent quality or release clearance.
