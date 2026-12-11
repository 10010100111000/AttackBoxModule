#!/usr/bin/env python3
"""Generate a stable, versioned Bike Flag and update both Challenge Flag quizzes."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_FILE = ROOT / "labs/bike/flags/root.txt"
MANIFEST_DIR = ROOT / "labs/bike/flags/releases"
CHALLENGES = (
    ROOT / "challenges/bike/Bike.md",
    ROOT / "challenges/bike-web/Bike Web.md",
)
VERSION_RE = re.compile(
    r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$"
)
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
QUIZ_RE = re.compile(r"(?ms)^~~~quiz[ \t]*\n(?P<body>.*?)^~~~[ \t]*$")
ANSWER_RE = re.compile(r'(?m)^answer: "[^"]+"$')


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def update_flag_answer(path: Path, flag: str) -> None:
    content = path.read_text(encoding="utf-8")
    flag_blocks = [
        match for match in QUIZ_RE.finditer(content)
        if re.search(r"(?m)^kind: flag[ \t]*$", match.group("body"))
    ]
    if len(flag_blocks) != 1:
        raise SystemExit(f"expected exactly one Flag quiz block in {path}, found {len(flag_blocks)}")

    block = flag_blocks[0]
    updated_body, count = ANSWER_RE.subn(f'answer: "{flag}"', block.group("body"))
    if count != 1:
        raise SystemExit(f"expected exactly one answer in the Flag quiz block in {path}, found {count}")
    updated = content[:block.start("body")] + updated_body + content[block.end("body"):]
    path.write_text(updated, encoding="utf-8")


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
        flag = manifest.get("flag")
        if manifest.get("version") != version or not isinstance(flag, str) or not FLAG_RE.fullmatch(flag):
            raise SystemExit("existing Bike release manifest is invalid")
        action = "reused"
    else:
        flag = new_flag()
        manifest = {"version": version, "format": "TTP{16-lowercase-base32}", "flag": flag}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    FLAG_FILE.write_text(flag + "\n", encoding="utf-8")
    for challenge in CHALLENGES:
        update_flag_answer(challenge, flag)

    print(f"Bike release {version}: {action}; one random 80-bit Flag")
    print(f"Manifest: {manifest_path.relative_to(ROOT)}")
    print("Target root Flag and both Challenge answers synchronized; value is not printed.")


if __name__ == "__main__":
    main()
