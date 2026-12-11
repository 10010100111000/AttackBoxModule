#!/usr/bin/env python3
"""Generate a versioned Pebbles Root Flag and synchronize image seed and Challenge."""
from __future__ import annotations
import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_FILE = ROOT / "labs/pebbles/flags/root.txt"
MANIFEST_DIR = ROOT / "labs/pebbles/flags/releases"
CHALLENGE = ROOT / "challenges/camera-database/Camera Database.md"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\\{[a-z2-7]{16}\\}$")
QUIZ_BLOCK_RE = re.compile(r"(?ms)^~~~quiz[ \\t]*\\n(.*?)^~~~[ \\t]*$")

def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"

def synchronize_flag_answer(content: str, flag: str) -> str:
    blocks = list(QUIZ_BLOCK_RE.finditer(content))
    flag_blocks = [
        block for block in blocks
        if re.search(r"(?m)^kind:\\s*flag\\s*$", block.group(1))
    ]
    if len(flag_blocks) != 1:
        raise SystemExit(f"expected exactly one Flag Quiz block, found {len(flag_blocks)}")

    block = flag_blocks[0]
    answer_re = re.compile(r'(?m)^answer: "[^"]+"$')
    updated_block, count = answer_re.subn(f'answer: "{flag}"', block.group(0))
    if count != 1:
        raise SystemExit(f"expected exactly one answer in Flag Quiz, found {count}")
    return content[:block.start()] + updated_block + content[block.end():]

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
            raise SystemExit("Pebbles release manifest is invalid")
        action = "reused"
    else:
        flag = new_flag()
        manifest = {"version": version, "format": "TTP{16-lowercase-base32}", "flag": flag}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\\n", encoding="utf-8")
        action = "generated"
    FLAG_FILE.write_text(flag + "\\n", encoding="utf-8")
    content = CHALLENGE.read_text(encoding="utf-8")
    updated = synchronize_flag_answer(content, flag)
    if not re.search(r"(?m)^lab: pebbles$", updated):
        raise SystemExit("Challenge is not mapped to pebbles")
    CHALLENGE.write_text(updated, encoding="utf-8")
    print(f"Pebbles release {version}: {action}; baked Root Flag and Challenge answer synchronized")
    print("Flag value is intentionally not printed.")

if __name__ == "__main__":
    main()
