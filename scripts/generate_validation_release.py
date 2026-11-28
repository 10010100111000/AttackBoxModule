#!/usr/bin/env python3
"""Generate versioned Validation Flags and synchronize the image seeds and Challenge."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_DIR = ROOT / "labs/validation/flags"
MANIFEST_DIR = FLAG_DIR / "releases"
CHALLENGE = ROOT / "challenges/sql-injection/10-validation/Validation.md"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def validate_flags(flags: dict[str, str]) -> None:
    if set(flags) != {"user", "root"}:
        raise SystemExit("Validation release must contain User and Root Flags")
    if any(not isinstance(value, str) or not FLAG_RE.fullmatch(value) for value in flags.values()):
        raise SystemExit("Validation release contains an invalid Flag")
    if len(set(flags.values())) != 2:
        raise SystemExit("Validation User and Root Flags must be distinct")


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
            raise SystemExit("Validation release manifest version mismatch")
        flags = manifest.get("flags")
        if not isinstance(flags, dict):
            raise SystemExit("Validation release manifest is missing its flags object")
        validate_flags(flags)
        action = "reused"
    else:
        flags = {"user": new_flag(), "root": new_flag()}
        while len(set(flags.values())) != 2:
            flags = {"user": new_flag(), "root": new_flag()}
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }
        validate_flags(flags)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    FLAG_DIR.mkdir(parents=True, exist_ok=True)
    for name, value in flags.items():
        (FLAG_DIR / f"{name}.txt").write_text(value + "\n", encoding="utf-8")

    content = CHALLENGE.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: validation$", content):
        raise SystemExit("Validation Challenge is not mapped to the validation Lab")
    answer_re = re.compile(r'(?m)^answer: "([^"]+)"$')
    matches = list(answer_re.finditer(content))
    expected = [flags["user"], flags["root"]]
    if len(matches) != len(expected):
        raise SystemExit(f"expected exactly two Challenge answers, found {len(matches)}")
    for match, value in reversed(list(zip(matches, expected))):
        content = content[:match.start()] + f'answer: "{value}"' + content[match.end():]
    CHALLENGE.write_text(content, encoding="utf-8")

    print(f"Validation release {version}: {action}; two image seeds and Challenge answers synchronized")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
