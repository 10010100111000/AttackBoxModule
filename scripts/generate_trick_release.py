#!/usr/bin/env python3
"""Generate versioned Trick Flags and synchronize baked seeds with four Challenges."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/trick"
MANIFEST_DIR = LAB / "flags/releases"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
CHALLENGES = {
    "database": (ROOT / "challenges/trick-payroll-records/Payroll Records.md", ["database"]),
    "file": (ROOT / "challenges/trick-file-disclosure/File Disclosure.md", ["database", "file"]),
    "user": (ROOT / "challenges/trick-marketing-access/Marketing Access.md", ["database", "file", "user"]),
    "root": (ROOT / "challenges/trick-service-recovery/Service Recovery.md", ["database", "file", "user", "root"]),
}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    names = ("database", "file", "user", "root")
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("version") != version or set(flags) != set(names):
            raise SystemExit("existing Trick release manifest has invalid version or Flag set")
        if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in names):
            raise SystemExit("existing Trick release manifest contains an invalid Flag")
        if len(set(flags.values())) != len(names):
            raise SystemExit("Trick release Flags must all be distinct")
        action = "reused"
    else:
        flags = {name: new_flag() for name in names}
        while len(set(flags.values())) != len(names):
            flags = {name: new_flag() for name in names}
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    (LAB / "flags/database.txt").write_text(flags["database"] + "\n", encoding="utf-8")
    (LAB / "flags/file-disclosure.txt").write_text(flags["file"] + "\n", encoding="utf-8")
    (LAB / "user_flag.txt").write_text(flags["user"] + "\n", encoding="utf-8")
    (LAB / "root_flag.txt").write_text(flags["root"] + "\n", encoding="utf-8")

    for stage, (path, flag_names) in CHALLENGES.items():
        challenge = path.read_text(encoding="utf-8")
        matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', challenge))
        expected = [flags[name] for name in flag_names]
        if len(matches) != len(expected) or "lab: trick" not in challenge:
            raise SystemExit(f"{stage} Challenge Flag count does not match its progressive stage")
        for match, value in reversed(list(zip(matches, expected))):
            challenge = challenge[:match.start(1)] + value + challenge[match.end(1):]
        path.write_text(challenge, encoding="utf-8")

    print(f"Trick release {version}: {action}; four distinct Flag seeds and Challenge answers synchronized")


if __name__ == "__main__":
    main()
, challenge)
        expected = [flags[name] for name in flag_names]
        if answers != expected or "lab: trick" not in challenge:
            raise SystemExit(f"{stage} Challenge Flag order/count does not match its progressive stage")
        for old, value in zip(answers, expected):
            challenge = challenge.replace(f'answer: "{old}"', f'answer: "{value}"', 1)
        path.write_text(challenge, encoding="utf-8")

    print(f"Trick release {version}: {action}; four distinct Flag seeds and Challenge answers synchronized")


if __name__ == "__main__":
    main()
