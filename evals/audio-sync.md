# Audio synchronization evaluation · development 0.13.0

Baseline [0.12.0](https://github.com/jawirdev/copy-skills/commit/15dab61abfc5b1e859e955dbc58172efad4520b2) and [Field Test #01, P2](https://github.com/jawirdev/copy-skills/issues/12). This covers local tools and short exports. The original production and the broader creative benchmark remain open.

## What changed and why

The scanner already exposes 10 ms RMS/peak windows with container times. The audio helper already measures R128 levels, silence and RMS rises. Earlier finishing work (0.7) handles trims, fades, sample delays, limiting and verification. Beat analysis (0.8) estimates one tempo and candidate onsets. Source selection (0.10.1), frame-grid checks (0.11) and visual fidelity tools (0.12) remain in place. Duration projection and minimum holds still serve layout. None of these establish which visible phase should meet which sound.

- Keep the inexpensive nearest-anchor comparison for exploration. Use [explicit pairs](../skills/copy-skills/references/audio.md) for timing checks. In a 30 fps test, both visual frames 9 and 10 picked the 300 ms event. Pairing frame 10 with its intended 500 ms sound revealed a five-frame error.
- Reuse the pinned [librosa onset envelope](https://librosa.org/doc/0.10.2/generated/librosa.onset.onset_strength.html) and [beat tracker](https://librosa.org/doc/0.10.2/generated/librosa.beat.beat_track.html) over bounded windows. [Dynamic tempo](https://librosa.org/doc/0.10.2/generated/librosa.feature.tempo.html) is an alternative. Independent windows allow an unsupported section to be left blank without imposing a continuous pulse.
- Use [FFmpeg sidechain compression](https://ffmpeg.org/ffmpeg-filters.html#sidechaincompress) only when separate cues are chosen. Compare [Open Edits](https://github.com/kevinbadi/open-edits) and [Remotion skills](https://github.com/remotion-dev/skills) for word-based timing and frame-based authoring. This implementation accepts evidence from either workflow without installing transcription models or a specific renderer. Existing upstream credits remain in the skill.

## Reproduce

Use Python 3.9+ and the prerequisites in [CONTRIBUTING.md](../CONTRIBUTING.md). From the repo root run each checkout in a fresh process.

~~~sh
python -m pip install -r requirements-dev.txt
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s tests -p test_audio_sync.py -v
~~~

The focused file exists only in the new revision. [Test source](../tests/test_audio_sync.py) generates all inputs locally. Debian 13, Python 3.12.16, FFmpeg 7.1.6, NumPy 2.2.6, librosa 0.10.2.post1. Local full suite passed 93/93 before and 104/104 after, no skips. CI runs the same discovery on Ubuntu 24.04, Python 3.9 and 3.12. See the PR checks for exact job results.

| Experiment | Control | With the new option | Interpretation |
| --- | --- | --- | --- |
| Seeded 18 s noise bursts, 6 s each at 100 BPM, 150 BPM and silence | Global estimate 152.0 BPM | 99.38, 152.0 and no estimate | Local estimates within 2.1 BPM on these sections. Boundaries align with windows by design. |
| Decoded 2 s flash and AAC tone, 30 fps | Flash at frame 18, target attack at 700 ms | Re-encoded at suggested frame 21, both measured at 700 ms | 100 ms early to 0 ms measured error, 10 ms audio bins. A controlled retiming test, no automated editing. |
| Two 2 s AAC mixes, 48 kHz | 400 Hz bed at −18.07 dB during overlap | −29.27 dB during overlap, −18.07 dB after recovery | About 11.2 dB attenuation. The 1200 Hz key and 2600 Hz effect each changed by less than 0.1 dB in the measured overlap. |
| Mix validation | Existing decode, video hash, duration and peak checks | Also reject an injected +80 ms start in stream metadata | Staged output withheld. Fault injection tests the guard, not actual timestamp corruption. |

Mix measurements use single-sided FFT amplitude relative to full scale, 100–300, 710–790 and 1600–1900 ms, decoded mono. Encoded true peaks were −13.1 and −14.5 dBTP. Tones do not test speech intelligibility or perceived pumping.

For the 18 s fixture, a warm local timing run rotated baseline, new default and six-second windows in one process, one warmup each, 11 samples per case using perf_counter, OPENBLAS_NUM_THREADS=1. Medians were 57.2, 56.8 and 77.0 ms respectively, excluding decoding, import and first JIT. Treat the default difference as noise. The optional mode costs about 20 ms more here and uses one envelope computation, checked in tests. No claim about peak RAM or other hosts.

## Field observations and remaining limits

Local checks compared the two source roles and the existing export. Decoded audio matched the selected soundtrack. The global analysis still abstained. In six-second windows, even perfect beat/onset proximity coexisted with pulse correlation near 0.01. Do not interpret the mixed recording as ground truth for beat, speech or effect classification.

For the three published #12 candidate accents, a short decoded-frame check measured the first frame reaching 80% of the local maximum dark-pixel count in each horizontal third (grayscale below 95, rows 110–569, frames 393–428). At 30 fps, the visual markers followed the candidate anchors by roughly 37, 43 and 63 ms. This proxy differs from the original easing-progress measure. With a trial 20 ms tolerance the tool suggested shifts of −1, −1 and −2 frames. These suggestions remain unconfirmed. No field media was re-rendered or included here.

## Review and follow-up

- Untrusted plan values cannot supply filter syntax. Group membership and finite ranges are checked. Only generated labels and bounded numeric controls enter the new graph. Existing local protocol restrictions, no-overwrite, explicit base replacement and peak checks remain. Use a trusted media environment. These checks do not sandbox FFmpeg.
- Default beat fields matched the previous output on the selected soundtrack. Existing v1 profiles and static plans remain valid. Older mixers reject the new optional ducking field. Use a compatible FFmpeg build. The cue checker uses the standard library and the existing CFR limits.
- Listen at normal speed with authorized separate speech, music and effects. Compare static and ducked exports blind at matched loudness. Test gradual tempo changes and off-window transitions against independently marked beats. Evaluate uncertain and missed cues as well as timing error. No independent listener study, VFR retiming, source separation or universal quality claim.
