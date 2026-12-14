#!/usr/bin/env python3
"""Generate/reuse immutable Chemistry Flags and synchronize image and Challenges."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/chemistry"
FLAGS = LAB / "flags"
MANIFESTS = FLAGS / "releases"
CHALLENGES = {
    "user": ROOT / "challenges/chemistry-web/CIF Analyzer.md",
    "root": ROOT / "challenges/chemistry-linux/Monitoring Dashboard.md",
}
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def sync_answers(path: Path, values: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: chemistry$", content):
        raise SystemExit(f"Challenge is not mapped to Chemistry: {path}")
    quiz_pattern = re.compile(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$")
    flag_spans = []
    for block_match in quiz_pattern.finditer(content):
        block = block_match.group(1)
        kind = re.search(r"(?m)^kind:\s*(flag|question)\s*$", block)
        answer = re.search(r'(?m)^answer:\s*"([^"]+)"\s*$', block)
        if not kind or not answer:
            raise SystemExit(f"{path}: malformed Quiz block")
        if kind.group(1) == "flag":
            flag_spans.append((
                block_match.start(1) + answer.start(1),
                block_match.start(1) + answer.end(1),
            ))
    if len(flag_spans) != len(values):
        raise SystemExit(f"{path} must contain exactly {len(values)} Flag answers")
    for (start, end), value in reversed(list(zip(flag_spans, values))):
        content = content[:start] + value + content[end:]
    path.write_text(content, encoding="utf-8")


def validate_cif_trigger_quiz(path: Path) -> None:
    content = path.read_text(encoding="utf-8")
    quiz_pattern = re.compile(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$")
    matches = []
    for match in quiz_pattern.finditer(content):
        block = match.group(1)
        title = re.search(r"(?m)^title:\s*(.+?)\s*$", block)
        kind = re.search(r"(?m)^kind:\s*(flag|question)\s*$", block)
        answer = re.search(r'(?m)^answer:\s*"([^"]+)"\s*$', block)
        if title and kind and answer and kind.group(1) == "question":
            if (title.group(1), answer.group(1)) == ("确认 CIF 解析触发操作", "View"):
                matches.append(block)
    if len(matches) != 1:
        raise SystemExit(f"{path} must contain exactly one CIF parser trigger Quiz")
    if not re.search(r"(?m)^hint:\s*\|\s*$", matches[0]):
        raise SystemExit(f"{path} CIF parser trigger Quiz must include a Hint")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be numeric semver, e.g. 1.0.0")

    MANIFESTS.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFESTS / f"{args.version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        values = manifest.get("flags", {})
        if manifest.get("lab") != "chemistry" or manifest.get("version") != args.version:
            raise SystemExit("Chemistry release manifest Lab/version mismatch")
        if set(values) != {"user", "root"} or any(
            not isinstance(values[k], str) or not FLAG_RE.fullmatch(values[k])
            for k in ("user", "root")
        ):
            raise SystemExit("Chemistry manifest must contain two valid Flags")
        if len(set(values.values())) != 2:
            raise SystemExit("Chemistry release Flags must be distinct")
        action = "reused"
    else:
        values = {"user": new_flag(), "root": new_flag()}
        while values["user"] == values["root"]:
            values["root"] = new_flag()
        manifest = {
            "lab": "chemistry",
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": values,
            "locations": {
                "user": "/home/rosa/user.txt",
                "root": "/root/root.txt"
            },
            "notes": "Static release values are baked into the target image; startup never generates or rotates Flags."
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name, value in values.items():
        (FLAGS / f"{name}.txt").write_text(value + "\n", encoding="utf-8")
    sync_answers(CHALLENGES["user"], [values["user"]])
    sync_answers(CHALLENGES["root"], [values["user"], values["root"]])
    validate_cif_trigger_quiz(CHALLENGES["user"])

    print(f"Chemistry release {args.version}: {action}; two image goals and Flag answers synchronized.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
