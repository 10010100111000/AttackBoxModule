#!/usr/bin/env python3
"""Generate versioned BountyHunter Flags and synchronize image seeds with all Challenges."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/bountyhunter"
MANIFEST_DIR = LAB / "flags/releases"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
CHALLENGES = {
    "integrated": ROOT / "challenges/bountyhunter/BountyHunter.md",
    "xxe": ROOT / "challenges/bountyhunter-xml-external-entity/xml-external-entity.md",
}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def sync_answers(path: Path, expected: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    blocks = list(re.finditer(r"(?ms)^~~~quiz[ \\t]*\\n(.*?)^~~~[ \\t]*$", content))
    if not blocks or "lab: bountyhunter" not in content:
        raise SystemExit(f"{path}: missing Quiz blocks or lab: bountyhunter")
    matches = []
    for index, block in enumerate(blocks, start=1):
        body = block.group(1)
        kind = re.search(r"(?m)^kind: (question|flag)$", body)
        if kind is None:
            raise SystemExit(f"{path}: Quiz {index} has no valid kind")
        if kind.group(1) == "flag":
            answer = re.search(r'(?m)^answer: "([^"]+)"

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("version") != version or set(flags) != {"user", "root"}:
            raise SystemExit("existing BountyHunter release manifest is invalid")
        if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in ("user", "root")):
            raise SystemExit("existing BountyHunter manifest contains an invalid Flag")
        if flags["user"] == flags["root"]:
            raise SystemExit("BountyHunter User and Root Flags must be distinct")
        action = "reused"
    else:
        user, root = new_flag(), new_flag()
        while user == root:
            root = new_flag()
        flags = {"user": user, "root": root}
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    (LAB / "flags/user.txt").write_text(flags["user"] + "\n", encoding="utf-8")
    (LAB / "flags/root.txt").write_text(flags["root"] + "\n", encoding="utf-8")
    sync_answers(CHALLENGES["integrated"], [flags["user"], flags["root"]])
    sync_answers(CHALLENGES["xxe"], [])
    print(f"BountyHunter release {version}: {action}; two distinct baked Flags synchronized with the Web and Root Challenges")


if __name__ == "__main__":
    main()
, body)
            if answer is None:
                raise SystemExit(f"{path}: Flag Quiz {index} has no answer")
            matches.append((block.start(1) + answer.start(1), block.start(1) + answer.end(1)))
    if len(matches) != len(expected):
        raise SystemExit(f"{path}: expected {len(expected)} Flag answer(s), found {len(matches)}")
    for (start, end), flag in reversed(list(zip(matches, expected))):
        content = content[:start] + flag + content[end:]
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("version") != version or set(flags) != {"user", "root"}:
            raise SystemExit("existing BountyHunter release manifest is invalid")
        if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in ("user", "root")):
            raise SystemExit("existing BountyHunter manifest contains an invalid Flag")
        if flags["user"] == flags["root"]:
            raise SystemExit("BountyHunter User and Root Flags must be distinct")
        action = "reused"
    else:
        user, root = new_flag(), new_flag()
        while user == root:
            root = new_flag()
        flags = {"user": user, "root": root}
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    (LAB / "flags/user.txt").write_text(flags["user"] + "\n", encoding="utf-8")
    (LAB / "flags/root.txt").write_text(flags["root"] + "\n", encoding="utf-8")
    sync_answers(CHALLENGES["integrated"], [flags["user"], flags["root"]])
    sync_answers(CHALLENGES["xxe"], [flags["user"]])
    sync_answers(CHALLENGES["privesc"], [flags["user"], flags["root"]])
    print(f"BountyHunter release {version}: {action}; two distinct baked Flags synchronized with three Challenges")


if __name__ == "__main__":
    main()
