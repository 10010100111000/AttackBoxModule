#!/usr/bin/env python3
"""Create immutable OpenAdmin Flags and synchronize baked seeds with all Challenges."""
from __future__ import annotations
import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/openadmin"
FLAGS = LAB / "flags"
RELEASES = FLAGS / "releases"
NAMES = ("user", "root")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)$")
FLAG_RE = re.compile(r"^TTP\\{[a-z2-7]{16}\\}$")
CHALLENGES = {
    ROOT / "challenges/startpoint/openadmin/OpenAdmin.md": ("user", "root"),
    ROOT / "challenges/command-injection/openadmin/ona-xajax-rce.md": ("user",),
    ROOT / "challenges/linux-privilege-escalation/openadmin/nano-sudo.md": ("root",),
}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def load_or_create(version: str, check: bool) -> dict[str, str]:
    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("version") != version or set(flags) != set(NAMES):
            raise SystemExit(f"Invalid OpenAdmin release manifest: {manifest_path}")
        if manifest.get("format") != "TTP{16-lowercase-base32}":
            raise SystemExit(f"Unsupported OpenAdmin Flag format: {manifest_path}")
        if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in NAMES):
            raise SystemExit(f"Invalid OpenAdmin Flag value: {manifest_path}")
        if len(set(flags.values())) != len(NAMES):
            raise SystemExit("OpenAdmin User and Root Flags must be distinct")
        return flags
    if check:
        raise SystemExit(f"Missing OpenAdmin release manifest: {manifest_path}")
    flags = {name: new_flag() for name in NAMES}
    while len(set(flags.values())) != len(NAMES):
        flags = {name: new_flag() for name in NAMES}
    manifest = {
        "version": version,
        "format": "TTP{16-lowercase-base32}",
        "flags": flags,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\\n", encoding="utf-8")
    return flags


def sync_challenge(path: Path, names: tuple[str, ...], flags: dict[str, str], check: bool) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: openadmin$", content):
        raise SystemExit(f"Missing lab: openadmin binding: {path}")
    answer_re = re.compile(r'(?m)^answer: "([^"]+)"$')
    matches = list(answer_re.finditer(content))
    if len(matches) != len(names):
        raise SystemExit(f"Expected {len(names)} answer(s), found {len(matches)}: {path}")
    updated = content
    for match, name in reversed(list(zip(matches, names))):
        updated = updated[:match.start(1)] + flags[name] + updated[match.end(1):]
    if check:
        if updated != content:
            raise SystemExit(f"Challenge answer mismatch: {path}")
    else:
        path.write_text(updated, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("Version must be numeric semver, for example 0.1.0")
    flags = load_or_create(version, args.check)
    for name in NAMES:
        seed = FLAGS / f"{name}.txt"
        expected = flags[name] + "\\n"
        if args.check:
            if not seed.is_file() or seed.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"Flag seed mismatch: {seed}")
        else:
            seed.write_text(expected, encoding="utf-8")
    for path, names in CHALLENGES.items():
        sync_challenge(path, names, flags, args.check)
    action = "validated" if args.check else "generated or reused"
    print(f"OpenAdmin {version}: {action}; two immutable image seeds and three Challenge documents synchronized")


if __name__ == "__main__":
    main()
