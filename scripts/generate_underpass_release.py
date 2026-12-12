#!/usr/bin/env python3
"""Reuse immutable Underpass Flags and synchronize only Flag Quiz answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_DIR = ROOT / "labs/underpass/flags"
MANIFEST_DIR = FLAG_DIR / "releases"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
QUIZ_BLOCK_RE = re.compile(r"(?ms)^~~~quiz\s*\n.*?^~~~\s*$")
ANSWER_RE = re.compile(r'(?m)^answer:\s*"([^"]+)"\s*$')

CHALLENGES = {
    ROOT / "challenges/underpass/Underpass.md": ("user", "root"),
    ROOT / "challenges/underpass-snmp/SNMP Service Discovery.md": ("user",),
    ROOT / "challenges/underpass-mosh/Operations Terminal.md": ("root",),
}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def validate_flags(flags: dict[str, str]) -> None:
    if set(flags) != {"user", "root"}:
        raise SystemExit("Underpass release must contain User and Root Flags")
    if any(not isinstance(value, str) or not FLAG_RE.fullmatch(value) for value in flags.values()):
        raise SystemExit("Underpass release contains an invalid Flag")
    if len(set(flags.values())) != 2:
        raise SystemExit("Underpass User and Root Flags must be distinct")


def sync_answers(path: Path, stages: tuple[str, ...], flags: dict[str, str]) -> None:
    """Update only kind: flag Quiz answers and preserve Guided Mode Question answers."""
    content = path.read_text(encoding="utf-8")
    label = str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)
    if not re.search(r"(?m)^lab:\s*underpass\s*$", content):
        raise SystemExit(f"{label} is not bound to Underpass")

    found = 0

    def update_block(match: re.Match[str]) -> str:
        nonlocal found
        block = match.group(0)
        if not re.search(r"(?m)^kind:\s*flag\s*$", block):
            return block
        answers = list(ANSWER_RE.finditer(block))
        if len(answers) != 1:
            raise SystemExit(f"{label}: each Flag Quiz must contain exactly one answer")
        if found >= len(stages):
            raise SystemExit(f"{label}: found more Flag Quizzes than expected")
        stage = stages[found]
        answer = answers[0]
        found += 1
        return block[:answer.start(1)] + flags[stage] + block[answer.end(1):]

    updated = QUIZ_BLOCK_RE.sub(update_block, content)
    if found != len(stages):
        raise SystemExit(f"{label}: expected {len(stages)} Flag Quizzes, found {found}")
    path.write_text(updated, encoding="utf-8")


def load_or_create_release(version: str) -> dict[str, str]:
    manifest_path = MANIFEST_DIR / f"{version}.json"
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("version") != version:
            raise SystemExit("Underpass release manifest version mismatch")
        flags = manifest.get("flags")
        if not isinstance(flags, dict):
            raise SystemExit("Underpass release manifest is missing its flags object")
        validate_flags(flags)
        return flags

    flags = {"user": new_flag(), "root": new_flag()}
    while len(set(flags.values())) != 2:
        flags = {"user": new_flag(), "root": new_flag()}
    validate_flags(flags)
    manifest_path.write_text(
        json.dumps({"version": version, "flags": flags}, indent=2) + "\n",
        encoding="utf-8",
    )
    return flags


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be x.y.z")

    flags = load_or_create_release(version)
    FLAG_DIR.mkdir(parents=True, exist_ok=True)
    for name, value in flags.items():
        (FLAG_DIR / f"{name}.txt").write_text(value + "\n", encoding="utf-8")

    for path, stages in CHALLENGES.items():
        sync_answers(path, stages, flags)

    print(
        f"Underpass release {version}: immutable User/Root Flags and "
        f"{len(CHALLENGES)} Challenge Flag mappings synchronized"
    )
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
