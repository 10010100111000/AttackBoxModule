#!/usr/bin/env python3
"""Create/reuse versioned Perfection Flags and sync Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAGS = ROOT / "labs/perfection/flags"
RELEASES = FLAGS / "releases"
WEB_CHALLENGE = ROOT / "challenges/perfection-web/Weighted Grades.md"
LINUX_CHALLENGE = ROOT / "challenges/perfection-linux/From Susan to Root.md"
NAMES = ("user", "root")
FLAG_RE = re.compile(r"TTP\{[a-z2-7]{16}\}")
VERSION_RE = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
LOCATIONS = {"user": "/home/susan/user.txt", "root": "/root/root.txt"}
PERMISSIONS = {"user": "susan:susan 0640", "root": "root:root 0600"}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").lower().rstrip("=")
    return f"TTP{{{token}}}"


def sync_answers(path: Path, expected: int, values: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: perfection$", content):
        raise SystemExit(f"Missing perfection Lab binding: {path}")
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != expected:
        raise SystemExit(f"{path} must contain exactly {expected} Flag answers")
    for match, value in reversed(list(zip(matches, values))):
        content = content[:match.start(1)] + value + content[match.end(1):]
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("Version must use MAJOR.MINOR.PATCH format")

    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / f"{args.version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        values = manifest.get("flags", {})
        if manifest.get("lab") != "perfection" or manifest.get("version") != args.version:
            raise SystemExit("Perfection release Manifest lab/version mismatch")
        if not isinstance(values, dict) or set(values) != set(NAMES):
            raise SystemExit("Perfection release must contain User and Root Flags")
        if any(not isinstance(values[name], str) or not FLAG_RE.fullmatch(values[name]) for name in NAMES):
            raise SystemExit("Perfection release Flag format mismatch")
        if len(set(values.values())) != 2:
            raise SystemExit("Perfection release Flags must be distinct")
        if manifest.get("locations") != LOCATIONS or manifest.get("permissions") != PERMISSIONS:
            raise SystemExit("Perfection release locations/permissions mismatch")
        action = "reused"
    else:
        values = {name: new_flag() for name in NAMES}
        while len(set(values.values())) != 2:
            values = {name: new_flag() for name in NAMES}
        manifest = {
            "lab": "perfection",
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": values,
            "locations": LOCATIONS,
            "permissions": PERMISSIONS,
            "notes": "Static release values are baked into the image and do not change at container startup."
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        (FLAGS / f"{name}.txt").write_text(values[name] + "\n", encoding="utf-8")
    sync_answers(WEB_CHALLENGE, 1, [values["user"]])
    sync_answers(LINUX_CHALLENGE, 2, [values["user"], values["root"]])
    print(f"Perfection {args.version}: {action}; image seeds and Challenge answers synchronized")


if __name__ == "__main__":
    main()
