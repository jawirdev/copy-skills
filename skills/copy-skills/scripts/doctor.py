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

    return {
        "python": {"version": ".".join(map(str, sys.version_info[:3])),
                   "meets_minimum": sys.version_info >= (3, 9)},
        "executables_on_path": {name: bool(shutil.which(name))
                                for name in ("ffmpeg", "ffprobe", "node", "npm")},
        "optional_python_modules": {name: module(name) for name in ("PIL", "numpy", "cv2", "librosa")},
        "scope": "Local inventory only; no installs, codec tests, media inspection or host capability checks.",
        "next": "Verify actual media access, required codecs/filters and a short render when needed."
    }


if __name__ == "__main__":
    print(json.dumps(inventory(), indent=2))
