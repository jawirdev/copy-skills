# Contributing

Use a focused branch and pull request. Keep the skill portable and avoid changes unrelated to the proposed improvement.

## Feature freeze

Until the [release gates](evals/release-checklist.md) are reviewed, limit changes to reproducible defects, security, compatibility, documentation and evaluation. For an exception record a material blocker, alternatives, regression coverage and rollback plan in the PR. Keep user work and private evaluation materials outside the repository. Check the [workflow map](evals/architecture.md) to find affected tests and interfaces.

## Local setup

Install Python 3.11+, FFmpeg/ffprobe with libx264, and at least two local font families for font matching tests. From the repository root:

```sh
python3 -m venv .venv
# Activate the environment for your operating system.
python -m pip install --only-binary=:all: -r requirements-dev.txt
python -B -m unittest discover -s tests -v
```

The core tools use the standard library; image/font/layer tools use the bundled requirements file.

## Changes

- Keep the skill entry point compact; put detailed procedures in references.
- Use relative paths and preserve existing public script arguments and profile compatibility, or document migrations.
- Add regression tests for code changes and update the manual evaluation cases for behavior changes.
- Report the environment, commands, test output, skipped tests and limitations. Do not claim cross-agent support or fidelity without evidence.
- Use generated or appropriately licensed test inputs. Never commit customer footage, transcripts, private profiles, credentials or outputs.
- Contributions are licensed under MIT.

For bug reports, include a minimal reproduction, Python/FFmpeg versions, expected and actual behavior, and sanitized logs.
