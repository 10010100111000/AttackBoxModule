#!/usr/bin/env python3
"""Generate or verify Cat's immutable versioned Flags and progressive Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/cat"
RELEASE_DIR = LAB / "flags/releases"
FLAG_FILES = {
    "web": LAB / "flags/web.txt",
    "user": LAB / "flags/user.txt",
    "root": LAB / "flags/root.txt",
}
CHALLENGES = {
    ROOT / "challenges/cat-contest/Cat Contest.md": ["web"],
    ROOT / "challenges/cat-user/Cat User.md": ["web", "user"],
    ROOT / "challenges/cat-complete/Cat.md": ["web", "user", "root"],
}
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def flag_answer_spans(content: str, path: Path) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    blocks = list(re.finditer(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$", content))
    if not blocks:
        raise ValueError(f"{path}: no Quiz blocks found")
    for index, block in enumerate(blocks, start=1):
        body = block.group(1)
        kind = re.search(r"(?m)^kind: (question|flag)$", body)
        answers = list(re.finditer(r'(?m)^answer: "([^"]+)"$', body))
        if kind is None or len(answers) != 1:
            raise ValueError(f"{path}: Quiz {index} must have one kind and exactly one answer")
        if kind.group(1) == "flag":
            answer = answers[0]
            spans.append((block.start(1) + answer.start(1), block.start(1) + answer.end(1)))
    return spans


def read_challenge_flags(path: Path) -> list[str]:
    content = path.read_text(encoding="utf-8")
    return [content[start:end] for start, end in flag_answer_spans(content, path)]


def update_challenge_flags(path: Path, expected: list[str], check: bool) -> None:
    content = path.read_text(encoding="utf-8")
    spans = flag_answer_spans(content, path)
    if len(spans) != len(expected):
        raise ValueError(f"{path}: expected {len(expected)} Flag Quiz answers, found {len(spans)}")

    updated = content
    for (start, end), flag in reversed(list(zip(spans, expected))):
        updated = updated[:start] + flag + updated[end:]

    if check:
        if updated != content:
            raise ValueError(f"{path}: Flag answers are out of sync with release manifest")
    else:
        path.write_text(updated, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be numeric semver, e.g. 1.0.0")

    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASE_DIR / f"{args.version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("version") != args.version or set(flags) != set(FLAG_FILES):
            raise SystemExit("existing Cat release manifest is invalid")
        if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in FLAG_FILES):
            raise SystemExit("existing Cat release contains an invalid Flag")
        if len(set(flags.values())) != 3:
            raise SystemExit("Cat Web, User and Root Flags must be distinct")
        action = "reused"
    elif args.check:
        raise SystemExit(f"missing Cat release manifest: {manifest_path}")
    else:
        flags = {name: new_flag() for name in FLAG_FILES}
        while len(set(flags.values())) != 3:
            flags = {name: new_flag() for name in FLAG_FILES}
        manifest = {
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name, path in FLAG_FILES.items():
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8").strip() != flags[name]:
                raise SystemExit(f"Cat {name} Flag seed is out of sync")
        else:
            path.write_text(flags[name] + "\n", encoding="utf-8")

    for path, stages in CHALLENGES.items():
        if not path.is_file():
            raise SystemExit(f"missing Cat Challenge: {path}")
        expected = [flags[name] for name in stages]
        if args.check:
            if read_challenge_flags(path) != expected:
                raise SystemExit(f"Cat Challenge Flag sequence is out of sync: {path}")
        else:
            update_challenge_flags(path, expected, check=False)

    print(
        f"Cat release {args.version} {('verified' if args.check else 'synchronized')}: "
        "Web checkpoint, cumulative User Challenge and complete Root Challenge"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
