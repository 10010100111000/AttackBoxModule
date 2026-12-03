#!/usr/bin/env python3
"""Generate immutable-per-version Health Flags and synchronize all cumulative Challenges."""
from __future__ import annotations
import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/health"
FLAG_DIR = LAB / "flags"
MANIFEST_DIR = FLAG_DIR / "releases"
FLAG_NAMES = ("web", "user", "root")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
CHALLENGES = {
    "web": (ROOT / "challenges/health-web/HTTP Monitoring.md", ["web"]),
    "user": (ROOT / "challenges/health-user/SSH Access.md", ["web", "user"]),
    "root": (ROOT / "challenges/health-root/Root Access.md", ["web", "user", "root"]),
}

def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"

def validate_flags(flags: dict[str, str]) -> None:
    if set(flags) != set(FLAG_NAMES):
        raise SystemExit("Health manifest must contain web, user and root Flags")
    if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in FLAG_NAMES):
        raise SystemExit("Health manifest contains an invalid Flag")
    if len(set(flags.values())) != len(FLAG_NAMES):
        raise SystemExit("Health release Flags must be distinct")

def sync_answers(path: Path, expected: list[str], check: bool) -> None:
    content = path.read_text(encoding="utf-8")
    if "lab: health" not in content:
        raise SystemExit(f"{path.relative_to(ROOT)} is not bound to Health")
    pattern = re.compile(r'(?m)^answer: "([^"]+)"$')
    matches = list(pattern.finditer(content))
    if len(matches) != len(expected):
        raise SystemExit(f"{path.relative_to(ROOT)}: expected {len(expected)} answers, found {len(matches)}")
    actual = [match.group(1) for match in matches]
    if check:
        if actual != expected:
            raise SystemExit(f"{path.relative_to(ROOT)}: Challenge answers differ from the release manifest")
        return
    for match, value in reversed(list(zip(matches, expected))):
        content = content[:match.start(1)] + value + content[match.end(1):]
    path.write_text(content, encoding="utf-8")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")
    manifest_path = MANIFEST_DIR / f"{version}.json"
    if not manifest_path.is_file():
        raise SystemExit(f"Health release manifest does not exist: {manifest_path.relative_to(ROOT)}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("version") != version:
        raise SystemExit("Health release manifest version mismatch")
    flags = manifest.get("flags")
    if not isinstance(flags, dict):
        raise SystemExit("Health release manifest is missing its flags object")
    validate_flags(flags)
    for name in FLAG_NAMES:
        seed = FLAG_DIR / f"{name}.txt"
        if parser.parse_args().check:
            if not seed.is_file() or seed.read_text(encoding="utf-8") != flags[name] + "\n":
                raise SystemExit(f"Health {name} image seed differs from the release manifest")
        else:
            seed.write_text(flags[name] + "\n", encoding="utf-8")
    for key, (path, names) in CHALLENGES.items():
        sync_answers(path, [flags[name] for name in names], parser.parse_args().check)
    print(f"Health release {version}: {'verified' if parser.parse_args().check else 'synchronized'}; three Flags and cumulative Challenge answers checked")

if __name__ == "__main__":
    main()
