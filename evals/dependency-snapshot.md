# Dependency snapshot · 20 December 2026

[Decision and limitations](technical-security.md) · [PR 19](https://github.com/jawirdev/copy-skills/pull/19)

Local columns are the resolved closure of the five initial test roots (Pillow, NumPy, opencv-python-headless, librosa and development-only PyYAML). Follow installed Requires-Dist recursively for the current interpreter, evaluating environment markers without extras. The new floors on msgpack, requests and urllib3 constrain existing transitive dependencies. Local excludes unrelated host software. CI columns come from pip list --format=freeze including installer tools and any runner extras. A dash means absent from that inventory.

- L and C are existing and clean Linux CPython 3.12 environments (28 and 30 project packages).
- Old 39 and Old 312 are [pre-migration CI](https://github.com/jawirdev/copy-skills/actions/runs/50568465627) on Python 3.9 and 3.12.
- New 311, New 312, Win and Mac are [revised CI](https://github.com/jawirdev/copy-skills/actions/runs/50568774892). Win and Mac use Python 3.12 for the native image test. These are observations at dependency resolution, not a lock for future Python installs.

| Distribution | L | C | Old 39 | Old 312 | New 311 | New 312 | Win | Mac |
|---|---|---|---|---|---|---|---|---|
| argcomplete | — | — | — | — | — | — | 3.9.1 | — |
| audioread | 3.1.0 | 3.1.0 | 3.1.0 | 3.1.0 | 3.1.0 | 3.1.0 | — | — |
| certifi | 2026.10.19 | 2026.11.20 | 2026.11.20 | 2026.11.20 | 2026.11.20 | 2026.11.20 | — | 2026.11.20 |
| cffi | 2.1.1 | 2.1.1 | 2.0.0 | 2.1.1 | 2.1.1 | 2.1.1 | — | — |
| charset-normalizer | 3.5.3 | 3.5.3 | 3.5.3 | 3.5.3 | 3.5.3 | 3.5.3 | — | — |
| click | — | — | — | — | — | — | 8.5.1 | — |
| cloudpickle | — | 3.1.3 | — | 3.1.3 | 3.1.3 | 3.1.3 | — | — |
| colorama | — | — | — | — | — | — | 0.4.6 | — |
| decorator | 5.3.2 | 5.3.2 | 5.3.2 | 5.3.2 | 5.3.2 | 5.3.2 | — | — |
| filelock | — | — | — | — | — | — | 4.5.3 | — |
| idna | 3.18 | 3.22 | 3.20 | 3.22 | 3.22 | 3.22 | — | — |
| joblib | 1.5.3 | 1.6.0 | 1.5.3 | 1.6.0 | 1.6.0 | 1.6.0 | — | — |
| lazy-loader | 0.6 | 0.6 | 0.6 | 0.6 | 0.6 | 0.6 | — | — |
| librosa | 0.10.2.post1 | 0.10.2.post1 | 0.10.2.post1 | 0.10.2.post1 | 0.10.2.post1 | 0.10.2.post1 | — | — |
| llvmlite | 0.50.0 | 0.50.0 | 0.43.0 | 0.50.0 | 0.50.0 | 0.50.0 | — | — |
| msgpack | 1.2.4 | 1.2.4 | 1.1.2 | 1.2.4 | 1.2.4 | 1.2.4 | — | — |
| narwhals | — | 2.31.0 | — | 2.31.0 | 2.31.0 | 2.31.0 | — | — |
| numba | 0.68.1 | 0.68.1 | 0.60.0 | 0.68.1 | 0.68.1 | 0.68.1 | — | — |
| numpy | 2.2.6 | 2.2.6 | 2.0.2 | 2.2.6 | 2.2.6 | 2.2.6 | — | — |
| opencv-python-headless | 4.11.0.86 | 4.11.0.86 | 4.11.0.86 | 4.11.0.86 | 4.11.0.86 | 4.11.0.86 | — | — |
| packaging | 26.4 | 26.4 | 26.3 | 26.4 | 26.4 | 26.4 | 26.4 | — |
| pillow | 13.0.0 | 13.0.0 | 11.3.0 | 13.0.0 | 13.0.0 | 13.0.0 | 13.0.0 | 13.0.0 |
| pip | — | — | 26.0.1 | 26.3 | 26.3 | 26.3 | 26.3.1 | 26.3.1 |
| pipx | — | — | — | — | — | — | 1.21.3 | — |
| platformdirs | 4.16.0 | 4.16.0 | 4.4.0 | 4.16.0 | 4.16.0 | 4.16.0 | 4.14.10 | — |
| pooch | 1.9.0 | 1.9.0 | 1.9.0 | 1.9.0 | 1.9.0 | 1.9.0 | — | — |
| pycparser | 3.0 | 3.12 | 2.23 | 3.12 | 3.12 | 3.12 | — | — |
| pyyaml | 6.0.3 | 6.0.5 | 6.0.3 | 6.0.5 | 6.0.5 | 6.0.5 | — | — |
| requests | 2.34.2 | 2.34.2 | 2.32.5 | 2.34.2 | 2.34.2 | 2.34.2 | — | — |
| scikit-learn | 1.8.0 | 1.10.0 | 1.6.1 | 1.10.0 | 1.9.1 | 1.10.0 | — | — |
| scipy | 1.17.0 | 1.18.1 | 1.13.1 | 1.18.1 | 1.17.1 | 1.18.1 | — | — |
| setuptools | — | — | 79.0.1 | — | 84.2.1 | — | — | — |
| soundfile | 0.14.0 | 0.14.0 | 0.13.1 | 0.14.0 | 0.14.0 | 0.14.0 | — | — |
| soxr | 1.2.0 | 1.2.0 | 1.2.0 | 1.2.0 | 1.2.0 | 1.2.0 | — | — |
| threadpoolctl | 3.6.0 | 3.8.0 | 3.7.0 | 3.8.0 | 3.8.0 | 3.8.0 | — | — |
| typing-extensions | 4.16.0 | 4.16.0 | 4.16.0 | 4.16.0 | 4.16.0 | 4.16.0 | — | — |
| urllib3 | 2.8.1 | 2.8.1 | 2.6.3 | 2.8.1 | 2.8.1 | 2.8.1 | — | — |
| userpath | — | — | — | — | — | — | 1.9.2 | — |

## Advisory matches

Queried the [PyPI release JSON](https://docs.pypi.org/api/json/) for each of 68 distinct public name/version pairs. Check that the returned version matches and inspect the vulnerabilities array, excluding withdrawn records. The following matches appeared only in Old 39. Use the linked release JSON for aliases, detail and fixed versions. Counts below collapse PYSEC aliases into GHSA identifiers. Severity and reachability vary. There is no evidence here of exploitation. Empty results do not cover embedded libraries, the OS or private advisories.

| Package | Observed | Distinct GHSA IDs | Action |
|---|---|---:|---|
| [msgpack](https://pypi.org/pypi/msgpack/1.1.2/json) | 1.1.2 | 2 | advanced ≥1.2.3 |
| [pillow](https://pypi.org/pypi/pillow/11.3.0/json) | 11.3.0 | 59 | media ≥13 |
| [pip](https://pypi.org/pypi/pip/26.0.1/json) | 26.0.1 | 4 | CI installer ≥26.2 |
| [requests](https://pypi.org/pypi/requests/2.32.5/json) | 2.32.5 | 1 | advanced ≥2.33 |
| [setuptools](https://pypi.org/pypi/setuptools/79.0.1/json) | 79.0.1 | 2 | CI ≥84.1 if present |
| [urllib3](https://pypi.org/pypi/urllib3/2.6.3/json) | 2.6.3 | 5 | advanced ≥2.8 |

Recheck the installed versions for every distribution environment. The legacy Python check now uses only the standard library with site packages disabled, without installing the old dependency graph. This does not repair an old installation or certify its interpreter.

## Engine test dependencies

The [Remotion](engine-smoke/remotion/package-lock.json) and [HyperFrames](engine-smoke/hyperframes/package-lock.json) lockfiles include versions, transitive edges, registry URLs, integrity and available license fields. On Linux, compare node_modules/.package-lock.json for actual installed entries with the checked-in locks. Optional platform packages make the counts different.

| Local Node 24.24.0 and npm 11.21.3 | Installed entries | Locked dependencies | npm audit |
|---|---:|---:|---|
| Remotion before | 241 | 290 | 5 moderate entries from one advisory |
| Remotion after | 238 | 287 | 0 |
| HyperFrames after | 77 | 128 | 0 before and after |

Use a disposable copy of each fixture. Run `npm ci --ignore-scripts --no-audit --no-fund`, `npm ls --all` and `npm audit --json` with registry access approved. npm audit transmits dependency data. Do not run on a private project without permission. Node 22.24.0 in CI runs the actual browser renders. Both package managers can resolve different platform artifacts. The lockfiles do not attest to subsequently downloaded browsers or native binaries.

## License inventory

The skill ships its own MIT license and upstream MIT notices. Wheel metadata in the clean environment includes MIT variants, BSD variants, Apache-2.0, ISC, PSF-2.0, MPL-2.0 (certifi) and LGPL-2.1-or-later (soxr). NumPy and SciPy carry additional bundled notices. Native component examples include libsndfile 1.2.2, FreeType 2.14.3, libtiff 4.7.2 and OpenCV reporting libavcodec 59.37.100 and libavformat 59.27.100. These differ from the command-line FFmpeg. Check upstream notices, actual builds and vendor backports before distribution. No redistribution approval for those binaries follows from this inventory.
