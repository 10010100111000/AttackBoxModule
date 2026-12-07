#!/usr/bin/env python3
"""Generate or reuse immutable Titanic Flags and synchronize Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/titanic"
FLAGS = LAB / "flags"
RELEASES = FLAGS / "releases"
NAMES = ("user", "root")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
CHALLENGES = {
    "titanic-web": (ROOT / "challenges/titanic-web/Titanic Booking.md", ("user",)),
    "titanic-linux": (ROOT / "challenges/titanic-linux/Titanic Root.md", ("user", "root")),
}
LOCATIONS = {"user": "/home/developer/user.txt", "root": "/root/root.txt"}
PERMISSIONS = {"user": "developer:developer 0400", "root": "root:root 0400"}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return "TTP{" + token + "}"


def validate(flags: dict[str, str]) -> None:
    if set(flags) != set(NAMES):
        raise SystemExit("Titanic release must contain exactly user and root Flags")
    if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in NAMES):
        raise SystemExit("Titanic release contains an invalid Flag")
    if len(set(flags.values())) != len(NAMES):
        raise SystemExit("Titanic release Flags must be distinct")


def sync_answers(path: Path, names: tuple[str, ...], flags: dict[str, str]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: titanic$", content):
        raise SystemExit("Challenge is not bound to lab: titanic: " + str(path.relative_to(ROOT)))
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != len(names):
        raise SystemExit("Unexpected Flag answer count in " + str(path.relative_to(ROOT)))
    for match, name in reversed(list(zip(matches, names))):
        content = content[:match.start(1)] + flags[name] + content[match.end(1):]
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must use numeric semver, e.g. 0.1.0")

    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / (args.version + ".json")
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("lab") != "titanic" or manifest.get("version") != args.version:
            raise SystemExit("Existing Titanic manifest has a Lab/version mismatch")
        validate(flags)
        if manifest.get("locations") != LOCATIONS or manifest.get("permissions") != PERMISSIONS:
            raise SystemExit("Existing Titanic manifest locations/permissions differ from the current contract")
        action = "reused"
    else:
        flags = {name: new_flag() for name in NAMES}
        while len(set(flags.values())) != len(NAMES):
            flags = {name: new_flag() for name in NAMES}
        manifest = {
            "lab": "titanic",
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
            "locations": LOCATIONS,
            "permissions": PERMISSIONS,
            "notes": [
                "User is retrieved through the normal developer SSH account after Gitea credential recovery.",
                "Root is retrieved only after the actual ImageMagick AppImage root-stage path is verified."
            ]
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        (FLAGS / (name + ".txt")).write_text(flags[name] + "\n", encoding="utf-8")
    for path, names in CHALLENGES.values():
        sync_answers(path, names, flags)

    print("Titanic release " + args.version + ": " + action + "; two immutable Flags synchronized.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
