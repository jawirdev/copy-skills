"""Shared local media contracts. Standard library only, no renderer imports."""
from fractions import Fraction
from pathlib import Path
import re

MAX_FRAMES = 36000
MAX_SECONDS = 600
MAX_MS = MAX_SECONDS * 1000


def rate(value):
    if type(value) is int:
        result = Fraction(value)
    elif isinstance(value, str) and re.fullmatch(r"[1-9][0-9]{0,5}/[1-9][0-9]{0,5}", value):
        result = Fraction(value)
    else:
        raise ValueError("FPS must be an integer or a positive rational string.")
    if not 1 <= result <= 120:
        raise ValueError("Supported FPS range is 1–120.")
    return result


def timeline(fps, frames):
    if type(frames) is not int or not 1 <= frames <= MAX_FRAMES or frames > fps * MAX_SECONDS:
        raise ValueError("Use 1–36000 frames covering at most 600 seconds.")


def dimensions(width, height, *, even=False):
    if (any(type(n) is not int or not 16 <= n <= 7680 for n in (width, height))
            or width * height > 7680 * 4320):
        raise ValueError("Use sides of 16–7680 pixels and at most 7680 × 4320 pixels total.")
    if even and (width % 2 or height % 2):
        raise ValueError("Use even dimensions for yuv420p.")


# Limit detailed ffprobe reports even if the actual input exceeds its declared
# grid. Allow extra packets for codecs without a one-to-one frame mapping.
PACKET_LIMIT = MAX_FRAMES * 2 + 1
PROBE_LIMIT = ("-read_intervals", f"%+#{PACKET_LIMIT}", "-count_packets")


def checked_stream(data):
    if len(data.get("streams", [])) != 1 or not data.get("frames"):
        raise ValueError("Expected a moving video stream with timestamps.")
    stream = data["streams"][0]
    try:
        packets = int(stream["nb_read_packets"])
    except (KeyError, TypeError, ValueError):
        raise ValueError("Missing video packet count. Check ffprobe support.") from None
    if not 0 < packets < PACKET_LIMIT or len(data["frames"]) > MAX_FRAMES:
        raise ValueError("Video exceeds the frame or packet budget. Check shorter parts.")
    return stream


def bind(values):
    bindings = {}
    for item in values:
        key, sep, value = item.partition("=")
        if not sep or not key or not value or key in bindings:
            raise ValueError("Use unique ID=PATH asset bindings.")
        bindings[key] = Path(value)
    return bindings
