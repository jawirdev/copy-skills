"""Shared local media contracts. Standard library only, no renderer imports."""
from fractions import Fraction
from pathlib import Path
import re
from contextlib import contextmanager
import threading
import time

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


def manifest_path(directory, name, allow_roots=()):
    """Constrain data-selected paths to the local workspace and trusted CLI roots."""
    base = Path(directory).resolve(strict=True)
    relative = Path(name)
    if (not name or chr(0) in name or name.startswith(("//", "\\")) or
            (relative.drive and not relative.is_absolute()) or ":" in name[len(relative.drive):]):
        raise ValueError("Use a local filesystem path.")
    path = (base / relative).resolve()
    if path.is_relative_to(base):
        return path
    for root in allow_roots:
        root = Path(root).resolve(strict=True)
        if root.is_dir() and path.is_relative_to(root):
            return path
    raise ValueError("Path outside manifest directory. Use a reviewed --allow-root.")


def revision(source):
    st = source.stat()
    return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)


@contextmanager
def watch_pipes(processes, seconds):
    """Interrupt blocked decoder reads or encoder writes. One timer per render."""
    done = threading.Event()
    deadline = time.monotonic() + seconds
    expired = False

    def progress():
        nonlocal deadline
        deadline = time.monotonic() + seconds

    def stop():
        for proc in processes:
            if proc.poll() is None:
                proc.kill()

    def watch():
        nonlocal expired
        while not done.wait(max(0, deadline - time.monotonic())):
            if time.monotonic() >= deadline:
                expired = True
                stop()
                return

    thread = threading.Thread(target=watch, daemon=True)
    thread.start()
    try:
        yield progress
    finally:
        done.set()
        thread.join()
        stop()
        if expired:
            raise TimeoutError("Media pipeline stalled. Check input and resources.")
