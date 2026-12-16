#!/usr/bin/env python3
"""Generate immutable five-stage Era Flags and synchronize all six Challenges.

This runs at authoring/release time. Container startup never creates a Flag.
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/era"
FLAGS = LAB / "flags"
RELEASES = FLAGS / "releases"
NAMES = ("archive", "ftp", "identity", "user", "root")
VERSION_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|1[0-9]*|[1-9]\d*)$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
ANSWER_RE = re.compile(r'(?m)^answer: "([^"]+)"


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def check_flags(version: str, record: dict) -> dict[str, str]:
    flags = record.get("flags")
    if record.get("version") != version or not isinstance(flags, dict) or set(flags) != set(NAMES):
        raise SystemExit("Invalid Era release Manifest version or stage set")
    if len(set(flags.values())) != len(NAMES) or not all(
        isinstance(value, str) and FLAG_RE.fullmatch(value) for value in flags.values()
    ):
        raise SystemExit("Malformed or duplicated Era release Flag")
    return flags


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true", help="Validate without writing")
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("Version must be numeric semver x.y.z")
    manifest_file = RELEASES / f"{version}.json"
    if manifest_file.is_file():
        flags = check_flags(version, json.loads(manifest_file.read_text(encoding="utf-8")))
        action = "reused"
    elif args.check:
        raise SystemExit(f"Missing release manifest: {manifest_file}")
    else:
        FLAGS.mkdir(parents=True, exist_ok=True)
        RELEASES.mkdir(parents=True, exist_ok=True)
        flags = {key: new_flag() for key in NAMES}
        while len(set(flags.values())) != len(NAMES):
            flags = {key: new_flag() for key in NAMES}
        record = {"version": version, "format": "TTP{16-lowercase-base32}", "flags": flags}
        manifest_file.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        path = FLAGS / f"{name}.txt"
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8").strip() != flags[name]:
                raise SystemExit(f"Era seed does not match Manifest: {path}")
        else:
            path.write_text(flags[name] + "\n", encoding="utf-8")

    for path, stages in CHALLENGES.items():
        source = path.read_text(encoding="utf-8")
        if not re.search(r"(?m)^lab: era$", source):
            raise SystemExit(f"Unexpected Lab binding: {path}")
        existing = ANSWER_RE.findall(source)
        if len(existing) != len(stages):
            raise SystemExit(f"Wrong quiz count in {path}: {len(existing)}")
        wanted = [flags[name] for name in stages]
        if args.check:
            if existing != wanted:
                raise SystemExit(f"Challenge answer(s) mismatch: {path}")
        else:
            items = iter(wanted)
            updated = ANSWER_RE.sub(lambda _: f'answer: "{next(items)}"', source)
            path.write_text(updated, encoding="utf-8")
    print(f"Era {version}: {action}; {len(NAMES)} Flag seeds and {len(CHALLENGES)} Challenges match")


if __name__ == "__main__":
    main()
)
CHALLENGES = {
    ROOT / "challenges/era-archive/Archive Access.md": ("archive",),
    ROOT / "challenges/era-identity/Identity Recovery.md": ("archive", "identity"),
    ROOT / "challenges/era-ftp/Credential Discovery.md": ("archive", "ftp"),
    ROOT / "challenges/era-user/Local Access.md": ("archive", "ftp", "identity", "user"),
    ROOT / "challenges/era-signer/Signature Audit.md": ("archive", "ftp", "identity", "user", "root"),
    ROOT / "challenges/era/Era.md": NAMES,
}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def check_flags(version: str, record: dict) -> dict[str, str]:
    flags = record.get("flags")
    if record.get("version") != version or not isinstance(flags, dict) or set(flags) != set(NAMES):
        raise SystemExit("Invalid Era release Manifest version or stage set")
    if len(set(flags.values())) != len(NAMES) or not all(
        isinstance(value, str) and FLAG_RE.fullmatch(value) for value in flags.values()
    ):
        raise SystemExit("Malformed or duplicated Era release Flag")
    return flags


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true", help="Validate without writing")
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("Version must be numeric semver x.y.z")
    manifest_file = RELEASES / f"{version}.json"
    if manifest_file.is_file():
        flags = check_flags(version, json.loads(manifest_file.read_text(encoding="utf-8")))
        action = "reused"
    elif args.check:
        raise SystemExit(f"Missing release manifest: {manifest_file}")
    else:
        FLAGS.mkdir(parents=True, exist_ok=True)
        RELEASES.mkdir(parents=True, exist_ok=True)
        flags = {key: new_flag() for key in NAMES}
        while len(set(flags.values())) != len(NAMES):
            flags = {key: new_flag() for key in NAMES}
        record = {"version": version, "format": "TTP{16-lowercase-base32}", "flags": flags}
        manifest_file.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        path = FLAGS / f"{name}.txt"
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8").strip() != flags[name]:
                raise SystemExit(f"Era seed does not match Manifest: {path}")
        else:
            path.write_text(flags[name] + "\n", encoding="utf-8")

    for path, stages in CHALLENGES.items():
        source = path.read_text(encoding="utf-8")
        if not re.search(r"(?m)^lab: era$", source):
            raise SystemExit(f"Unexpected Lab binding: {path}")
        existing = ANSWER_RE.findall(source)
        if len(existing) != len(stages):
            raise SystemExit(f"Wrong quiz count in {path}: {len(existing)}")
        wanted = [flags[name] for name in stages]
        if args.check:
            if existing != wanted:
                raise SystemExit(f"Challenge answer(s) mismatch: {path}")
        else:
            items = iter(wanted)
            updated = ANSWER_RE.sub(lambda _: f'answer: "{next(items)}"', source)
            path.write_text(updated, encoding="utf-8")
    print(f"Era {version}: {action}; {len(NAMES)} Flag seeds and {len(CHALLENGES)} Challenges match")


if __name__ == "__main__":
    main()
