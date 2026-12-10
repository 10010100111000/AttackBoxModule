#!/usr/bin/env python3
"""Compatibility shim for legacy Lab workflows.

Challenge-specific generated writeups are no longer produced from this script.
The repository-level lab-writeup-consistency workflow validates master writeups.
This shim keeps older per-Lab CI jobs working while they migrate to that
workflow, and exposes the small parsing helpers used by Lab-local checks.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import OrderedDict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def parse_sections(text: str) -> tuple[str, OrderedDict[str, str]]:
    common_match = re.search(
        r"<!-- TTP-WRITEUP:COMMON:BEGIN -->\s*(.*?)\s*<!-- TTP-WRITEUP:COMMON:END -->",
        text,
        flags=re.S,
    )
    if common_match is None:
        raise ValueError("Missing TTP-WRITEUP COMMON markers")

    stages: OrderedDict[str, str] = OrderedDict()
    pattern = re.compile(
        r"<!-- TTP-WRITEUP:STAGE:BEGIN ([a-z0-9-]+) -->\s*(.*?)\s*<!-- TTP-WRITEUP:STAGE:END \1 -->",
        flags=re.S,
    )
    for match in pattern.finditer(text):
        stage_id, body = match.groups()
        if stage_id in stages:
            raise ValueError("Duplicate writeup stage: " + stage_id)
        stages[stage_id] = body.strip()
    if not stages:
        raise ValueError("Missing TTP-WRITEUP STAGE markers")
    return common_match.group(1).strip(), stages


def parse_mapping(path: Path) -> dict[str, list[str]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    mapping = payload.get("challenges", payload)
    if not isinstance(mapping, dict):
        raise ValueError("Challenge mapping must be an object")
    return mapping


def challenge_title(challenge_dir: Path, expected_lab: str) -> str:
    for path in sorted(challenge_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        frontmatter = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, flags=re.S)
        if frontmatter is None:
            continue
        lab_match = re.search(r"(?m)^lab:\s*([a-z0-9-]+)\s*$", frontmatter.group(1))
        title_match = re.search(r"(?m)^#\s+(.+?)\s*$", text)
        if lab_match and lab_match.group(1) == expected_lab and title_match:
            return title_match.group(1).strip()
    raise ValueError(
        "No Challenge Markdown with lab={!r} and an H1 title in {}".format(
            expected_lab, challenge_dir
        )
    )


def validate_master(lab_dir: Path) -> None:
    master = lab_dir / "writeup.md"
    if not master.is_file():
        return
    common, stages = parse_sections(master.read_text(encoding="utf-8"))
    if not common:
        raise ValueError("Empty COMMON section in " + str(master))
    if any(not body.strip() for body in stages.values()):
        raise ValueError("Empty STAGE section in " + str(master))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lab", help="Lab slug under labs/")
    parser.add_argument("--check", action="store_true")
    parser.parse_args()

    # Legacy workflows used this command to materialize Challenge writeups.
    # The current repository policy keeps master writeups as the source of
    # truth and does not generate Challenge-facing writeups automatically.
    # Validate the master structure only; do not create or modify files.
    args = parser.parse_args()
    lab_dirs = [ROOT / "labs" / args.lab] if args.lab else sorted((ROOT / "labs").iterdir())
    for lab_dir in lab_dirs:
        if not lab_dir.is_dir():
            raise SystemExit("Unknown Lab directory: " + str(lab_dir))
        try:
            validate_master(lab_dir)
        except (OSError, ValueError) as error:
            raise SystemExit(str(error)) from error
    mode = "check" if args.check else "legacy sync compatibility"
    print("PASS: {} completed without generating Challenge-specific writeups.".format(mode))


if __name__ == "__main__":
    main()
