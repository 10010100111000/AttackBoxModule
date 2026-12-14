#!/usr/bin/env python3
"""Generate/reuse immutable Editorial Flags and synchronize the Challenge Flag answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/editorial"
FLAGS = LAB / "flags"
RELEASES = FLAGS / "releases"
CHALLENGE = ROOT / "challenges/editorial/editorial.md"
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def sync_flag_answers(path: Path, expected: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: editorial$", content):
        raise SystemExit(f"{path}: missing lab: editorial")
    quiz_pattern = re.compile(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$")
    spans = []
    for block_match in quiz_pattern.finditer(content):
        block = block_match.group(1)
        kind = re.search(r"(?m)^kind:\s*(flag|question)\s*$", block)
        answer = re.search(r'(?m)^answer:\s*"([^"]+)"\s*$', block)
        if not kind or not answer:
            raise SystemExit(f"{path}: malformed Quiz block")
        if kind.group(1) == "flag":
            spans.append((
                block_match.start(1) + answer.start(1),
                block_match.start(1) + answer.end(1),
            ))
    if len(spans) != len(expected):
        raise SystemExit(f"{path}: expected {len(expected)} Flag answers, found {len(spans)}")
    for (start, end), value in reversed(list(zip(spans, expected))):
        content = content[:start] + value + content[end:]
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")

    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        values = manifest.get("flags", {})
        if manifest.get("lab") != "editorial" or manifest.get("version") != version:
            raise SystemExit("Editorial release manifest Lab/version mismatch")
        if set(values) != {"user", "root"} or any(
            not isinstance(values[name], str) or not FLAG_RE.fullmatch(values[name])
            for name in ("user", "root")
        ):
            raise SystemExit("Editorial manifest must contain two valid Flags")
        if values["user"] == values["root"]:
            raise SystemExit("Editorial User and Root Flags must be distinct")
        action = "reused"
    else:
        values = {"user": new_flag(), "root": new_flag()}
        while values["user"] == values["root"]:
            values["root"] = new_flag()
        manifest = {
            "lab": "editorial",
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": values,
            "locations": {
                "user": "/home/dev/user.txt",
                "root": "/root/root.txt",
            },
            "notes": "Immutable release values are baked into the image; per-instance overrides are reserved for isolated acceptance tests.",
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    (FLAGS / "user.txt").write_text(values["user"] + "\n", encoding="utf-8")
    (FLAGS / "root.txt").write_text(values["root"] + "\n", encoding="utf-8")
    sync_flag_answers(CHALLENGE, [values["user"], values["root"]])
    print(f"Editorial release {version}: {action}; two immutable Flag seeds synchronized.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
