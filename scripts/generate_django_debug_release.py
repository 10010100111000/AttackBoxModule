#!/usr/bin/env python3
"""Generate or read-only verify a version-pinned Django Debug XSS Flag."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_FILE = ROOT / "labs/django-debug-xss/flags/user.txt"
MANIFEST_DIR = ROOT / "labs/django-debug-xss/flags/releases"
CHALLENGE = ROOT / "challenges/harbor-registry/Harbor-Lights.md"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
QUIZ_RE = re.compile(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def challenge_flag_answer(text: str) -> str:
    blocks = QUIZ_RE.findall(text)
    flag_answers = []
    for index, block in enumerate(blocks, start=1):
        fields = {}
        for line in block.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                fields[key.strip()] = value.strip()
        if fields.get("kind") == "flag":
            if fields.get("hint") != "|" or fields.get("match") != "trim" or "answer" not in fields:
                raise SystemExit(f"Flag Quiz {index} must contain one answer, Hint and trim matching")
            flag_answers.append(fields["answer"].strip('"'))
    if len(flag_answers) != 1:
        raise SystemExit(f"expected exactly one Flag Quiz, found {len(flag_answers)}")
    return flag_answers[0]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true", help="verify Manifest, seed and Challenge without modifying files")
    args = parser.parse_args()
    version = args.version
    check = args.check
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 1.0.0")

    if not check:
        MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flag = manifest.get("flag")
        if manifest.get("version") != version or not isinstance(flag, str) or not FLAG_RE.fullmatch(flag):
            raise SystemExit("existing release manifest is invalid")
        action = "reused"
    elif check:
        raise SystemExit(f"missing Django Debug XSS release manifest: {manifest_path.relative_to(ROOT)}")
    else:
        flag = new_flag()
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flag": flag,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    if not CHALLENGE.is_file():
        raise SystemExit(f"missing Challenge document: {CHALLENGE.relative_to(ROOT)}")
    text = CHALLENGE.read_text(encoding="utf-8")
    actual_answer = challenge_flag_answer(text)

    if check:
        if not FLAG_FILE.is_file() or FLAG_FILE.read_text(encoding="utf-8") != flag + "\n":
            raise SystemExit("Django Debug XSS image Flag seed is out of sync")
        if actual_answer != flag:
            raise SystemExit("Django Debug XSS Challenge answer is out of sync")
        print(f"Django Debug XSS {version}: verified; Manifest, image seed and Challenge answer match")
        return

    FLAG_FILE.parent.mkdir(parents=True, exist_ok=True)
    FLAG_FILE.write_text(flag + "\n", encoding="utf-8")
    if actual_answer != flag:
        blocks = list(QUIZ_RE.finditer(text))
        updated = text
        changed = 0
        for block in reversed(blocks):
            body = block.group(1)
            if not re.search(r"(?m)^kind: flag$", body):
                continue
            replacement, count = re.subn(
                r'(?m)^answer: "[^"]+"$',
                f'answer: "{flag}"',
                body,
            )
            if count != 1:
                raise SystemExit("expected exactly one answer field in the Flag Quiz")
            updated = updated[:block.start(1)] + replacement + updated[block.end(1):]
            changed += count
        if changed != 1:
            raise SystemExit(f"expected to update exactly one Flag Quiz, updated {changed}")
        CHALLENGE.write_text(updated, encoding="utf-8")

    print(f"Django Debug XSS release {version}: {action}; one random 80-bit Flag")
    print(f"Manifest: {manifest_path.relative_to(ROOT)}")
    print("靶机 Flag 与 Challenge 答案已从同一 Manifest 同步；不输出 Flag 值。")


if __name__ == "__main__":
    main()
