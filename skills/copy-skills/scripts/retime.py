"""Project a Copy Skills style profile onto a new duration in milliseconds."""
import argparse
from fractions import Fraction
import json
from pathlib import Path


def project(profile, target):
    if not isinstance(profile, dict) or type(profile.get("version")) is not int or profile["version"] != 1:
        raise ValueError("Expected a v1 profile.")
    source = profile.get("duration_ms")
    if type(source) is not int or source <= 0 or type(target) is not int or target <= 0:
        raise ValueError("Source and target must be positive integer milliseconds.")
    if (not isinstance(profile.get("rules"), dict) or not isinstance(profile.get("events"), list)
            or not profile["events"]):
        raise ValueError("Supply rules and at least one event.")
    scale = Fraction(target, source)
    events, seen = [], set()
    for e in profile["events"]:
        if not isinstance(e, dict):
            raise ValueError("Each event must be an object.")
        name = e.get("id")
        start, end = e.get("start_ms"), e.get("end_ms")
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError(f"Invalid or duplicate event ID: {name}")
        seen.add(name)
        if (type(start) is not int or type(end) is not int or
                not 0 <= start < end <= source):
            raise ValueError(f"Invalid source range: {name}")
        if e.get("timing") not in ("scale", "fixed"):
            raise ValueError(f"Unknown timing mode: {name}")
        minimum = e.get("min_ms", 1)
        if type(minimum) is not int or minimum < 1:
            raise ValueError(f"Invalid minimum: {name}")
        # Map shared endpoints once by the same rounding rule.
        a = round(start * scale)
        b = round(end * scale) if e["timing"] == "scale" else a + end - start
        if b > target or b - a < minimum:
            raise ValueError(f"Replan {name}: exceeds target or minimum hold.")
        item = dict(e, start_ms=a, end_ms=b)
        if "cue_ms" in e and "cue_offset_ms" not in e:
            raise ValueError(f"Replan {name}: supply cue_offset_ms instead of an absolute cue.")
        if "cue_offset_ms" in e:
            if type(e["cue_offset_ms"]) is not int:
                raise ValueError(f"Invalid cue offset: {name}")
            cue = a + e["cue_offset_ms"]
            if not 0 <= cue < target:
                raise ValueError(f"Replan {name}: sound cue outside timeline.")
            item["cue_ms"] = cue
        events.append(item)
    return {"source_duration_ms": source, "target_ms": target, "rules": profile["rules"],
            "events": sorted(events, key=lambda item: item["start_ms"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("target_ms", type=int)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plan = project(json.loads(args.profile.read_text(encoding="utf-8-sig")), args.target_ms)
    with args.output.open("x", encoding="utf-8") as result:
        json.dump(plan, result, indent=2, ensure_ascii=False)
        result.write("\n")
