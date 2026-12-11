#!/usr/bin/env python3
"""Maintain and check a versioned Funnel Flag without changing Question answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/funnel"
MANIFEST_DIR = LAB / "flags/releases"
CHALLENGE = ROOT / "challenges/funnel/Funnel.md"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
FENCE_RE = re.compile(r"^(~{3,}|\x60{3,})(.*)$")


def flag_answer_span(content: str) -> tuple[int, int]:
    """Find the quoted answer value of the single top-level Flag Quiz."""
    header = re.match(r"\A---\n([\s\S]*?)\n---(?:\n|\Z)", content)
    if not header or re.findall(r"(?m)^lab:[ \t]*([^\n]+)$", header[1]) != ["funnel"]:
        raise ValueError("Funnel Challenge must have lab: funnel")
    spans = []
    fence = None
    info = ""
    body_start = 0
    offset = header.end()
    for line in content[offset:].splitlines(keepends=True):
        bare = line.rstrip("\r\n")
        if fence is None:
            opening = FENCE_RE.fullmatch(bare)
            if opening:
                fence, info = opening[1], opening[2].strip()
                body_start = offset + len(line)
        elif re.fullmatch(re.escape(fence[0]) + "{" + str(len(fence)) + ",}[ \t]*", bare):
            if info == "quiz":
                body = content[body_start:offset]
                kinds = re.findall(r"(?m)^kind:[ \t]*(\S+)[ \t]*$", body)
                if len(kinds) != 1 or kinds[0] not in {"question", "flag"}:
                    raise ValueError("each Funnel Quiz must have one recognized kind")
                if kinds[0] == "flag":
                    answers = list(re.finditer(r'(?m)^answer:[ \t]*"([^"\n]+)"[ \t]*$', body))
                    if len(answers) != 1 or len(re.findall(r"(?m)^answer:", body)) != 1:
                        raise ValueError("Flag Quiz must have exactly one quoted answer")
                    start, end = answers[0].span(1)
                    spans.append((body_start + start, body_start + end))
            fence = None
        offset += len(line)
    if fence is not None:
        raise ValueError("unclosed Markdown fence")
    if len(spans) != 1:
        raise ValueError("Funnel Challenge must contain exactly one Flag Quiz")
    return spans[0]


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def read_manifest(path: Path, version: str) -> str:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    flag = manifest.get("flag") if isinstance(manifest, dict) else None
    if not isinstance(flag, str) or not FLAG_RE.fullmatch(flag) or manifest.get("version") != version:
        raise ValueError("existing Funnel release manifest is invalid")
    return flag


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true", help="verify committed files without writing")
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        parser.error("version must be semantic version, e.g. 0.1.0")
    manifest_path = MANIFEST_DIR / f"{version}.json"
    seed = LAB / "flags/flag.txt"
    try:
        content = CHALLENGE.read_text(encoding="utf-8")
        start, end = flag_answer_span(content)
        if args.check:
            flag = read_manifest(manifest_path, version)
            if seed.read_text(encoding="utf-8").strip() != flag or content[start:end] != flag:
                raise ValueError("committed Manifest, seed and Flag Quiz disagree")
            print(f"PASS: Funnel {version} committed Manifest, seed and Flag Quiz agree")
            return
        if manifest_path.exists():
            flag = read_manifest(manifest_path, version)
            action = "reused"
        else:
            flag = new_flag()
            manifest = {"version": version, "format": "TTP{16-lowercase-base32}", "flag": flag,
                        "location": "PostgreSQL secrets.public.flag.value"}
            MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            action = "generated"
        seed.write_text(flag + "\n", encoding="utf-8")
        CHALLENGE.write_text(content[:start] + flag + content[end:], encoding="utf-8")
    except (OSError, ValueError) as error:
        raise SystemExit(f"Funnel release validation failed: {error}") from error
    print(f"Funnel release {version}: {action}; seed and Flag Quiz synchronized")


if __name__ == "__main__":
    main()
