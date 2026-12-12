#!/usr/bin/env python3
"""Generate versioned GoodGames Web Flags and update only the Flag Quiz answer."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_FILE = ROOT / "labs/goodgames/flags/user.txt"
MANIFEST_DIR = ROOT / "labs/goodgames/flags/releases"
CHALLENGE = ROOT / "challenges/goodgames/GoodGames.md"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
QUIZ_BLOCK_RE = re.compile(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$")
ANSWER_RE = re.compile(r'(?m)^answer: "([^"]+)"[ \t]*$')


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def parse_quiz_blocks(content: str):
    blocks = list(QUIZ_BLOCK_RE.finditer(content))
    if not blocks:
        raise SystemExit("GoodGames Challenge contains no Quiz blocks")

    for index, block in enumerate(blocks, start=1):
        body = block.group(1)
        kind = re.search(r"(?m)^kind:[ \t]*(question|flag)[ \t]*$", body)
        if not kind:
            raise SystemExit(f"Quiz {index} has no supported kind")
        if not re.search(r"(?m)^prompt:[ \t]*\|[ \t]*$", body):
            raise SystemExit(f"Quiz {index} has no block prompt")
        if len(ANSWER_RE.findall(body)) != 1:
            raise SystemExit(f"Quiz {index} must have exactly one quoted answer")
        if not re.search(r"(?m)^match:[ \t]*trim[ \t]*$", body):
            raise SystemExit(f"Quiz {index} must use match: trim")
        if kind.group(1) == "question" and not re.search(r"(?m)^hint:[ \t]*\|[ \t]*$", body):
            raise SystemExit(f"Question {index} has no block Hint")
    return blocks


def sync_flag_answer(flag: str) -> None:
    content = CHALLENGE.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: goodgames[ \t]*$", content):
        raise SystemExit("GoodGames Challenge has an incorrect lab binding")

    blocks = parse_quiz_blocks(content)
    flag_blocks = [
        block for block in blocks
        if re.search(r"(?m)^kind:[ \t]*flag[ \t]*$", block.group(1))
    ]
    if len(flag_blocks) != 1:
        raise SystemExit(f"expected exactly one Flag Quiz block, found {len(flag_blocks)}")

    block = flag_blocks[0]
    updated_block, count = ANSWER_RE.subn(f'answer: "{flag}"', block.group(0), count=1)
    if count != 1:
        raise SystemExit("failed to update the Flag Quiz answer")
    updated = content[:block.start()] + updated_block + content[block.end():]
    CHALLENGE.write_text(updated, encoding="utf-8")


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
            raise SystemExit("existing GoodGames release manifest is invalid")
        action = "reused"
    else:
        flag = new_flag()
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flag": flag,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    FLAG_FILE.parent.mkdir(parents=True, exist_ok=True)
    FLAG_FILE.write_text(flag + "\n", encoding="utf-8")
    sync_flag_answer(flag)

    print(f"GoodGames release {version}: {action}; image seed and Flag Quiz answer synchronized")
    print("Question answers are preserved; Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
