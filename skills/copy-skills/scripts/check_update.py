"""Read-only Copy Skills development version check; no installation."""
import argparse
import json
from pathlib import Path
import re
from http.client import HTTPException
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
URL = "https://raw.githubusercontent.com/jawirdev/copy-skills/main/skills/copy-skills/version.json"
MAX_BYTES = 16384


def validate(data):
    if (not isinstance(data, dict) or type(data.get("schema")) is not int
            or data["schema"] != 1 or data.get("skill") != "copy-skills"):
        raise ValueError("Invalid Copy Skills manifest.")
    version = data.get("version")
    component = r"(0|[1-9][0-9]{0,5})"
    pattern = rf"{component}\.{component}\.{component}(?:-rc\.{component})?"
    match = re.fullmatch(pattern, version) if isinstance(version, str) else None
    if not match:
        raise ValueError("Expected x.y.z or x.y.z-rc.N.")
    major, minor, patch, rc = match.groups()
    return int(major), int(minor), int(patch), rc is None, int(rc or 0)


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate manifest field.")
    return fields


def decode(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("Manifest too large.")
    data = json.loads(raw, object_pairs_hook=unique_fields)
    validate(data)
    return data


def read_local(path):
    if not Path(path).is_file():
        raise ValueError("Use a regular manifest file.")
    with Path(path).open("rb") as f:
        return decode(f.read(MAX_BYTES + 1))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def read_online():
    req = Request(URL, headers={"Accept": "application/json", "User-Agent": "copy-skills-version-check"})
    with build_opener(NoRedirect).open(req, timeout=5) as response:
        if response.geturl() != URL:
            raise ValueError("Unexpected manifest location.")
        return decode(response.read(MAX_BYTES + 1))


def compare(local, available):
    current, latest = validate(local), validate(available)
    return {"local_version": local["version"], "available_version": available["version"],
            "status": "update_available" if latest > current else
                      "local_ahead" if latest < current else "version_match",
            "note": "Version numbers only; verify source revision for exact package identity."}


def check(local_path=ROOT / "version.json", online=False, manifest=None):
    try:
        local = read_local(local_path)
    except (OSError, ValueError, RecursionError):
        return {"local_version": None, "status": "unknown", "reason": "Local manifest missing or invalid."}
    if not online and manifest is None:
        return {"local_version": local["version"], "status": "not_checked"}
    try:
        available = read_online() if online else read_local(manifest)
        result = compare(local, available)
        result["source"] = URL if online else "supplied_local_manifest"
        return result
    except (OSError, HTTPException, ValueError, RecursionError):
        return {"local_version": local["version"], "status": "unknown",
                "reason": "Available manifest could not be read or validated; keep current package."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--online", action="store_true", help="Permit a public HTTPS version lookup")
    group.add_argument("--manifest", type=Path, help="Compare with a supplied local manifest")
    args = parser.parse_args()
    print(json.dumps(check(online=args.online, manifest=args.manifest), indent=2))
