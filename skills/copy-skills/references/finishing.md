# Local finishing and renderer selection

Select the smallest existing renderer that supports the observed mechanism and target constraints. Do not force an advanced effect into the bundled 2D tool. For simple footage sequencing use roughcut.py, for supported graphic/image/text layers use layers.py (see [visual-effects.md](visual-effects.md)), and for final sound on a prepared MP4 use finish.py. For precise custom cuts, complex masking/tracking, optical flow, 3D or advanced compositing, use a capable installed editor or engine (e.g. Remotion or HyperFrames when available). See [external-renderers.md](external-renderers.md) for the optional local CLI bridge. Inspect actual capabilities and license; neither external engine is bundled. Do not implicitly install tools or send media externally.

## Explicit local audio mix

Copy [mix-example.json](mix-example.json) into the private work area and adapt the fictional values. Set duration_ms to the rounded duration of the base video stream (not container duration). Cue IDs are unique, asset IDs bind to local files, start_ms is target time, source_in_ms is offset from first decoded source audio sample, duration_ms is the intended cue length, gain_db is relative gain, and optional fade_in_ms/fade_out_ms are fades inside the cue. Cues may overlap. Do not cut essential speech or choose levels mechanically; review the actual mix.

~~~sh
python3 scripts/finish.py mix base.mp4 mix.json final.mp4 --asset music=music.wav --asset impact=impact.wav
~~~

The helper uses existing FFmpeg resampling, trimming, fades, sample delay, mix and limiter filters (https://ffmpeg.org/ffmpeg-filters.html). It handles up to 32 explicit cues and a zero-start MP4 up to ten minutes; use a full editor for larger or more complex projects. It resamples to stereo 48 kHz, uses a 0.8 sample-peak limiter with compensated lookahead, encodes AAC, copies the video stream, checks the encoded true peak against -1 dBFS and verifies decoded video-frame equality. It rejects out-of-range cues and short decoded sources instead of silently padding those cues. Silence pads the final timeline, not the source cues. Gain is explicit; limiting is a safety measure, not loudness normalization or a substitute for mixing.

Existing base audio is never silently discarded: set replace_base_audio true only if replacement is wanted, and explicitly include an exported, correctly aligned source track if its sound should remain. Do not reset the original A/V relationship when exporting. Confirm audio start and offsets, especially AAC priming or delayed original audio. The mixer does not discover beats, separate stems, loop cues or source effects. No claim of artistic quality from technical checks.

## Optional sidechain ducking

When separate dialogue and music cues are available, add a top-level field like this to a v1 plan, using actual cue IDs. Omit the field for unchanged static mixing.

~~~json
{"ducking":{"key_ids":["voice"],"bed_ids":["music"],"threshold_db":-30,"ratio":4,"attack_ms":12,"release_ms":250}}
~~~

The two lists must be nonempty and disjoint. The summed keys after gain, fades and delay feed both the mix and FFmpeg [sidechaincompress](https://ffmpeg.org/ffmpeg-filters.html#sidechaincompress). Only the summed bed is attenuated. Unlisted effects bypass the compressor. The final limiter still affects the entire mix. The helper pads both groups to timeline length and uses [asetnsamples](https://ffmpeg.org/ffmpeg-filters.html#asetnsamples) for equal blocks. A premature compressor end now reaches the audio duration check. Verify both filters and listen through the last recovery.

Set threshold_db (−60 to 0 dB amplitude), ratio (1–20), attack_ms (0.01–2000) and release_ms (0.01–9000) by listening. These example values are illustrative. Compare against a static mix, especially first consonants, quiet gaps, music recovery and the loudest overlap. Listen for pumping and verify the encoded peak. Use a full editor for more complex routing.

## Technical verification

~~~sh
python3 scripts/finish.py verify final.mp4 --duration-ms 2000 --width 720 --height 1280 --audio present
~~~

Use expected values from the actual target brief and frame grid, not example numbers. The standalone verifier checks full decoding, duration (1 ms tolerance), dimensions, audio presence, stream count and measured true peak. It exits nonzero for failed expectations. Unsupported/missing metadata or decode failure is a blocker, not a pass. For nonzero-start media, variable frame rate or other layouts, inspect actual presentation timestamps using scan.py and a capable editor. Independently check intended cue timing on the encoded output, speech intelligibility, fades, crop, motion and readability. A technical pass does not establish artistic fidelity, all frame timestamps, subtitle accuracy, or actual listening coverage.

Keep the original base, plan, asset provenance and previous render. Never overwrite outputs. If technical checks fail, correct the plan or use another editor; do not hide failures. If only a silent preview is possible, label it.

For every renderer, including custom parallel production, follow [render-reliability.md](render-reliability.md) for actual per-part and final frame-grid checks; use [motion-quality.md](motion-quality.md) for continuity review. A valid container duration alone does not establish a complete video.
