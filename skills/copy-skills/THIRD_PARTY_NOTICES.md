# Third-party notices and upstream reuse

Copy Skills is MIT licensed. The following portions in scripts/pacing.py and scripts/audio.py were adapted from upstream MIT code retrieved on 2026-12-19. Git blob SHAs identify the exact source file contents; they are not commit SHAs.

## Open Edits

Source: https://github.com/kevinbadi/open-edits/blob/main/skills/reverse-engineer/scripts/study.py
Blob: `82611f50a147b5de1b35e4ae673a8d670e51c19b`. Adapted scene-detection and shot statistics. Removed downloads, automatic updates, short-shot exclusion and automatic candidate merging; local-only, explicit duration, validated cuts and evidence status. Also adapted the EBU R128 and silence parsing approach for scripts/audio.py; removed automatic transcription and downloads, added explicit track selection, local-only execution, failure checking and distinct time origins.

MIT License

Copyright (c) 2026 Kevin Bahrabadi

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


## REAV

Source: https://github.com/kunchenguid/reav/blob/main/skills/reav/scripts/compare.py
Blob: `e763ace6c3ee7f192a49823806274485022fd450`. Reused numeric difference formatting and normalized cut bins; wrapped in a validated comparison for like-for-like evidence.

MIT License

Copyright (c) 2026 reav contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


## Workflow inspiration (no source code copied)

ReelMimic (https://github.com/edenfunf/reelmimic): separate production/review responsibilities and before/after evidence. The review procedure here is newly written; separate-agent availability depends on the host.

Video Shotcraft (https://github.com/Vincentwei1021/video-shotcraft): technique-card selection by shot function and target constraints. Local starter cards are newly authored; no upstream recipe code, assets or Apache-licensed files are copied.

No upstream media, fonts, models, network download logic or cloud services are bundled.
