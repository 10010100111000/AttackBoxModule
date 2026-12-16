#!/usr/bin/env python3
"""Generate or validate immutable Era Flags and cumulative Challenge answers.

This script runs at authoring/release time only. Container startup never
creates, rotates, or injects Flags.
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
NAMES = ("archive", "identity", "ftp", "user", "root")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
ANSWER_RE = re.compile(r'(?m)^answer: "([^"\r\n]+)"$')

# Identity and FTP are separate branches after the Archive foothold. Local
# Access needs both branches; Signature Audit and the integrated Challenge
# require the complete five-Flag path.
CHALLENGES = {
    ROOT / "challenges/era-archive/Archive Access.md": ("archive",),
    ROOT / "challenges/era-identity/Identity Recovery.md": ("archive", "identity"),
    ROOT / "challenges/era-ftp/Credential Discovery.md": ("archive", "ftp"),
    ROOT / "challenges/era-user/Local Access.md": ("archive", "ftp", "identity", "user"),
    ROOT / "challenges/era-signer/Signature Audit.md": ("archive", "ftp", "identity", "user", "root"),
    ROOT / "challenges/era/Era.md": ("archive", "ftp", "identity", "user", "root"),
}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def validate_manifest(version: str, record: dict) -> dict[str, str]:
    flags = record.get("flags")
    if record.get("version") != version or not isinstance(flags, dict) or set(flags) != set(NAMES):
        raise SystemExit("Invalid Era release Manifest version or stage set")
    if len(set(flags.values())) != len(NAMES) or not all(
        isinstance(value, str) and FLAG_RE.fullmatch(value) for value in flags.values()
    ):
        raise SystemExit("Malformed or duplicated Era release Flag")
    return flags


def read_challenge_answers(path: Path, expected_count: int) -> tuple[str, list[str]]:
    source = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: era$", source):
        raise SystemExit(f"Unexpected Lab binding: {path}")
    answers = ANSWER_RE.findall(source)
    if len(answers) != expected_count:
        raise SystemExit(f"Wrong Flag Quiz count in {path}: expected {expected_count}, found {len(answers)}")
    return source, answers


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true", help="Validate committed Manifest, seeds and Quiz answers without writing")
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("Version must be numeric semver x.y.z")

    manifest_path = RELEASES / f"{version}.json"
    if manifest_path.is_file():
        record = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = validate_manifest(version, record)
        action = "reused"
    elif args.check:
        raise SystemExit(f"Missing immutable release Manifest: {manifest_path}")
    else:
        RELEASES.mkdir(parents=True, exist_ok=True)
        flags = {name: new_flag() for name in NAMES}
        while len(set(flags.values())) != len(NAMES):
            flags = {name: new_flag() for name in NAMES}
        record = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }
        manifest_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    # Validate all Challenge structures before changing any file.
    sources: dict[Path, str] = {}
    for path, stages in CHALLENGES.items():
        source, answers = read_challenge_answers(path, len(stages))
        wanted = [flags[name] for name in stages]
        if args.check and answers != wanted:
            raise SystemExit(f"Challenge answer mapping mismatch: {path}")
        sources[path] = source

    if args.check:
        for name in NAMES:
            seed = FLAGS / f"{name}.txt"
            if not seed.is_file() or seed.read_text(encoding="utf-8").strip() != flags[name]:
                raise SystemExit(f"Era Flag seed does not match Manifest: {seed}")
        print(f"Era {version}: Manifest, {len(NAMES)} Flag seeds and {len(CHALLENGES)} Challenge answer mappings match")
        return

    FLAGS.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        (FLAGS / f"{name}.txt").write_text(flags[name] + "\n", encoding="utf-8")

    for path, stages in CHALLENGES.items():
        source = sources[path]
        values = iter(flags[name] for name in stages)
        updated = ANSWER_RE.sub(lambda _: f'answer: "{next(values)}"', source)
        path.write_text(updated, encoding="utf-8")

    print(f"Era {version}: {action}; {len(NAMES)} Flag seeds and {len(CHALLENGES)} Challenge answer mappings synchronized")


if __name__ == "__main__":
    main()
