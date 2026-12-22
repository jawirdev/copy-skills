"""Report local prerequisites without installing or running external tools."""
import importlib.util
import json
import shutil
import sys


def inventory():
    def module(name):
        try:
            return "discoverable" if importlib.util.find_spec(name) else "not_found"
        except (ImportError, ValueError, AttributeError):
            return "unknown"

    tools = {name: bool(shutil.which(name)) for name in ("ffmpeg", "ffprobe", "node", "npm")}
    modules = {name: module(name) for name in ("PIL", "numpy", "cv2", "librosa")}
    media = ("ffmpeg", "ffprobe")
    needs = {
        "roughcut": ("ffmpeg",),
        "scan": media, "finish": media, "render_audit": media,
        "asset_quality": ("PIL",),
        "layers": media + ("PIL", "numpy"),
        "beats": media + ("librosa", "numpy"),
        "motion": ("cv2", "numpy", "PIL"),
        # Distinguish media decoding from already-reviewed local evidence.
        "measure": ("ffmpeg", "PIL"),
        "match_font": ("ffmpeg", "PIL", "numpy"),
        "font_review_stills": ("PIL", "numpy"),
        "font_review_video": ("ffmpeg", "PIL", "numpy"),
        "pacing_video": ("ffmpeg",),
        "pacing_reviewed": (),
        "audio_measure": media,
        "audio_onsets": (), "audio_sync": (), "audio_cues": (),
        "retime": (), "fit_holds": (), "motion_quality": (),
    }
    detected = {k for k, v in tools.items() if v}
    detected.update(k for k, v in modules.items() if v == "discoverable")
    return {
        "python": {"version": ".".join(map(str, sys.version_info[:3])),
                   "meets_minimum": sys.version_info >= (3, 9),
                   "meets_media_minimum": sys.version_info >= (3, 11)},
        "executables_on_path": tools,
        "optional_python_modules": modules,
        "missing_for": {task: [k for k in deps if k not in detected]
                        for task, deps in needs.items()},
        "scope": "Local inventory only; no installs, codec tests, media inspection or host capability checks.",
        "next": "Verify actual media access, required codecs/filters and a short render when needed."
    }


if __name__ == "__main__":
    print(json.dumps(inventory(), indent=2))
