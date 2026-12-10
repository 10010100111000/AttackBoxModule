#!/usr/bin/env python3
"""Generate a versioned Cursed Stale Policy Flag and synchronize the Challenge answer."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_FILE = ROOT / "labs/cursed-stale-policy/flag.txt"
MANIFEST_DIR = ROOT / "labs/cursed-stale-policy/flags/releases"
CHALLENGE = ROOT / "challenges/cursed-stale-policy/cursed-stale-policy.md"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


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
            raise SystemExit("Cursed Stale Policy release manifest is invalid")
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

    FLAG_FILE.write_text(flag + "\n", encoding="utf-8")
    content = CHALLENGE.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: cursed-stale-policy$", content):
        raise SystemExit("Challenge is not mapped to cursed-stale-policy")

    # A Challenge can contain several Guided Mode Questions. Only the answer
    # belonging to the single kind: flag Quiz is the versioned Flag.
    quiz_parts = content.split("~~~quiz")
    if len(quiz_parts) < 2:
        raise SystemExit("Challenge does not contain any Quiz blocks")

    updated_parts = [quiz_parts[0]]
    flag_quiz_count = 0
    for part in quiz_parts[1:]:
        block, separator, remainder = part.partition("~~~")
        if not separator:
            raise SystemExit("Challenge contains an unclosed Quiz block")

        kind_match = re.search(r"(?m)^kind:\\s*([a-z]+)\\s*$", block)
        if not kind_match or kind_match.group(1) not in {"question", "flag"}:
            raise SystemExit("Quiz block has a missing or unsupported kind")

        if kind_match.group(1) == "flag":
            flag_quiz_count += 1
            answer_re = re.compile(r'(?m)^answer:\\s*"[^"]*"\\s*
    print(f"Cursed Stale Policy release {version}: {action}; baked bot-cookie Flag and Challenge answer synchronized")
    print("Flag value is intentionally not printed.")


if __name__ == "__main__":
    main()
)
            block, count = answer_re.subn(f'answer: "{flag}"', block)
            if count != 1:
                raise SystemExit(f"expected exactly one answer in the Flag Quiz, found {count}")

        updated_parts.append(block + separator + remainder)

    if flag_quiz_count != 1:
        raise SystemExit(f"expected exactly one kind: flag Quiz, found {flag_quiz_count}")

    updated = "~~~quiz".join(updated_parts)
    CHALLENGE.write_text(updated, encoding="utf-8")

    print(f"Cursed Stale Policy release {version}: {action}; baked bot-cookie Flag and Challenge answer synchronized")
    print("Flag value is intentionally not printed.")


if __name__ == "__main__":
    main()
