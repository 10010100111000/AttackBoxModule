#!/usr/bin/env python3
"""Generate versioned Nibbles User/Root Flags and sync only Flag Quiz answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_DIR = ROOT / "labs/nibbles/flags"
MANIFEST_DIR = FLAG_DIR / "releases"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
QUIZ_BLOCK_RE = re.compile(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$")
ANSWER_RE = re.compile(r'(?m)^answer: "([^"]+)"[ \t]*$')

CHALLENGES = {
    "integrated": (ROOT / "challenges/nibbles/Nibbles.md", ["user", "root"]),
    "upload": (ROOT / "challenges/nibbles-my-image-upload/my-image-upload.md", ["user"]),
    "sudo": (ROOT / "challenges/nibbles-sudo-monitor/sudo-monitor.md", ["user", "root"]),
}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def validate_flags(flags: dict[str, str]) -> None:
    if set(flags) != {"user", "root"}:
        raise SystemExit("Nibbles manifest must contain User and Root Flags")
    if any(not isinstance(value, str) or not FLAG_RE.fullmatch(value) for value in flags.values()):
        raise SystemExit("Nibbles manifest contains an invalid Flag")
    if len(set(flags.values())) != 2:
        raise SystemExit("Nibbles User and Root Flags must be distinct")


def quiz_blocks(content: str, path: Path):
    blocks = list(QUIZ_BLOCK_RE.finditer(content))
    if not blocks:
        raise SystemExit(f"{path.relative_to(ROOT)}: no Quiz blocks found")
    for index, block in enumerate(blocks, start=1):
        body = block.group(1)
        if not re.search(r"(?m)^kind:[ \t]*(question|flag)[ \t]*$", body):
            raise SystemExit(f"{path.relative_to(ROOT)}: Quiz {index} has no supported kind")
        if not re.search(r"(?m)^prompt:[ \t]*\|[ \t]*$", body):
            raise SystemExit(f"{path.relative_to(ROOT)}: Quiz {index} has no block prompt")
        if len(ANSWER_RE.findall(body)) != 1:
            raise SystemExit(f"{path.relative_to(ROOT)}: Quiz {index} must have exactly one quoted answer")
        if not re.search(r"(?m)^match:[ \t]*trim[ \t]*$", body):
            raise SystemExit(f"{path.relative_to(ROOT)}: Quiz {index} must use match: trim")
        if re.search(r"(?m)^kind:[ \t]*question[ \t]*$", body):
            if not re.search(r"(?m)^hint:[ \t]*\|[ \t]*$", body):
                raise SystemExit(f"{path.relative_to(ROOT)}: Question {index} has no block Hint")
    return blocks


def sync_flag_answers(path: Path, values: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: nibbles[ \t]*$", content):
        raise SystemExit(f"{path.relative_to(ROOT)} is not bound to Nibbles")

    blocks = quiz_blocks(content, path)
    flag_blocks = [
        block for block in blocks
        if re.search(r"(?m)^kind:[ \t]*flag[ \t]*$", block.group(1))
    ]
    if len(flag_blocks) != len(values):
        raise SystemExit(
            f"{path.relative_to(ROOT)}: expected {len(values)} Flag Quiz blocks, found {len(flag_blocks)}"
        )

    for block, value in reversed(list(zip(flag_blocks, values))):
        updated_block, count = ANSWER_RE.subn(f'answer: "{value}"', block.group(0), count=1)
        if count != 1:
            raise SystemExit(f"{path.relative_to(ROOT)}: failed to update one Flag Quiz answer")
        content = content[:block.start()] + updated_block + content[block.end():]

    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("version") != version:
            raise SystemExit("Nibbles release manifest version mismatch")
        flags = manifest.get("flags")
        if not isinstance(flags, dict):
            raise SystemExit("Nibbles release manifest is missing its flags object")
        validate_flags(flags)
        action = "reused"
    else:
        flags = {"user": new_flag(), "root": new_flag()}
        while flags["user"] == flags["root"]:
            flags["root"] = new_flag()
        validate_flags(flags)
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    FLAG_DIR.mkdir(parents=True, exist_ok=True)
    for name, value in flags.items():
        (FLAG_DIR / f"{name}.txt").write_text(value + "\n", encoding="utf-8")

    for path, names in CHALLENGES.values():
        sync_flag_answers(path, [flags[name] for name in names])

    print(f"Nibbles release {version}: {action}; image seeds and Flag Quiz answers synchronized")
    print("Question answers are preserved; Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
