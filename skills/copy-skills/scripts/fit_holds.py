"""Allocate a contiguous target shot plan, respecting declared minimum holds."""
import argparse
import json
from pathlib import Path


def fit(spec, target):
    if type(target) is not int or target < 1:
        raise ValueError("Target must be positive integer milliseconds.")
    shots = spec.get("shots") if isinstance(spec, dict) else None
    if not isinstance(shots, list) or not shots:
        raise ValueError("Supply a nonempty shots list.")
    seen, minima, weights = set(), [], []
    for shot in shots:
        if not isinstance(shot, dict):
            raise ValueError("Each shot must be an object.")
        name, role = shot.get("id"), shot.get("role")
        minimum, preferred = shot.get("min_ms"), shot.get("preferred_ms")
        if (not isinstance(name, str) or not name.startswith("S") or
                len(name) < 2 or name in seen or not isinstance(role, str) or not role.strip()):
            raise ValueError("Supply unique S-prefixed IDs and nonempty roles.")
        if type(minimum) is not int or minimum < 1 or type(preferred) is not int or preferred < minimum:
            raise ValueError(f"Invalid minimum or preferred hold: {name}")
        seen.add(name)
        minima.append(minimum)
        weights.append(preferred - minimum)
    spare = target - sum(minima)
    if spare < 0:
        raise ValueError(f"Minimum holds exceed target by {-spare} ms; redesign or change duration.")
    if not sum(weights):
        weights = [1] * len(shots)
    total = sum(weights)
    parts = [divmod(spare * w, total) for w in weights]
    extra = [q for q, _ in parts]
    # Largest remainder allocation; stable input-order tie break.
    order = sorted(range(len(shots)), key=lambda i: (-parts[i][1], i))
    for i in order[:spare - sum(extra)]:
        extra[i] += 1
    start, events = 0, []
    for shot, minimum, bonus in zip(shots, minima, extra):
        end = start + minimum + bonus
        events.append({"id": shot["id"], "role": shot["role"],
                       "start_ms": start, "end_ms": end, "min_ms": minimum})
        start = end
    return {"target_ms": target, "events": events}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shot_spec", type=Path)
    parser.add_argument("target_ms", type=int)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plan = fit(json.loads(args.shot_spec.read_text(encoding="utf-8-sig")), args.target_ms)
    with args.output.open("x", encoding="utf-8") as result:
        json.dump(plan, result, indent=2, ensure_ascii=False)
        result.write("\n")
