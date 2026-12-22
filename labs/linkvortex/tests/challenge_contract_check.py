#!/usr/bin/env python3
"""Validate LinkVortex Challenge front matter, Quiz contracts and release Flags."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = json.loads(
    (ROOT / "labs/linkvortex/flags/releases/0.1.0.json").read_text(encoding="utf-8")
)
TAXONOMY = (ROOT / "docs/CHALLENGE_TAXONOMY.md").read_text(encoding="utf-8")

EXPECTED = {
    "challenges/linkvortex-web/BitByBit Hardware.md": {
        "category": "Web Security",
        "flag": MANIFEST["flags"]["user"],
        "tags": ["File Upload", "Credential Reuse", "SSH"],
    },
    "challenges/linkvortex-root/Maintenance Window.md": {
        "category": "Linux Privilege Escalation",
        "flag": MANIFEST["flags"]["root"],
        "tags": ["Sudo", "SSH", "Credential Reuse"],
    },
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("FAIL: " + message)


def parse_front_matter(text: str, path: str) -> tuple[dict[str, str], list[str], str]:
    require(text.startswith("---\n"), f"{path}: missing YAML front matter")
    end = text.find("\n---\n", 4)
    require(end >= 0, f"{path}: unterminated YAML front matter")
    front = text[4:end]
    body = text[end + 5:]
    scalars: dict[str, str] = {}
    for key in ("category", "level", "lab", "summary"):
        match = re.search(rf"(?m)^{re.escape(key)}:\\s*(.*?)\\s*$", front)
        require(match is not None, f"{path}: missing {key}")
        scalars[key] = match.group(1).strip()
    tag_block = re.search(r"(?ms)^tags:\\s*\\n((?:[ \\t]+- .*\\n?)+)", front)
    require(tag_block is not None, f"{path}: missing tags")
    tags = re.findall(r"(?m)^\\s+-\\s+(.+?)\\s*$", tag_block.group(1))
    return scalars, tags, body


def main() -> None:
    require(set(MANIFEST["flags"]) == {"user", "root"}, "Manifest must contain exactly User and Root Flags")
    require(MANIFEST["flags"]["user"] != MANIFEST["flags"]["root"], "User and Root Flags must be unique")

    for relative, expected in EXPECTED.items():
        path = ROOT / relative
        require(path.is_file(), f"missing Challenge: {relative}")
        scalars, tags, body = parse_front_matter(path.read_text(encoding="utf-8"), relative)
        require(scalars["category"] == expected["category"], f"{relative}: incorrect category")
        require(scalars["level"] == "easy", f"{relative}: incorrect level")
        require(scalars["lab"] == "linkvortex", f"{relative}: incorrect Lab binding")
        require(0 < len(scalars["summary"]) <= 140, f"{relative}: summary must be concise (<=140 characters)")
        require(tags == expected["tags"], f"{relative}: tags differ from the reviewed taxonomy selection")
        require(1 <= len(tags) <= 8 and all(0 < len(tag) <= 32 for tag in tags), f"{relative}: invalid tag count/length")
        for tag in tags:
            require(f"`{tag}`" in TAXONOMY, f"{relative}: tag is absent from CHALLENGE_TAXONOMY.md: {tag}")

        quizzes = re.findall(r"(?ms)^~~~quiz\\s*\\n(.*?)^~~~\\s*$", body)
        require(len(quizzes) == 1, f"{relative}: expected exactly one standalone Quiz block")
        quiz = quizzes[0]
        title = re.search(r"(?m)^title:\\s*(.+?)\\s*$", quiz)
        kind = re.search(r"(?m)^kind:\\s*(.+?)\\s*$", quiz)
        answer = re.search(r'(?m)^answer:\\s*"([^"]+)"\\s*$', quiz)
        match = re.search(r"(?m)^match:\\s*(.+?)\\s*$", quiz)
        prompt = re.search(r"(?ms)^prompt:\\s*\\|\\s*\\n(.+?)(?=^\\w+:|\\Z)", quiz)
        require(title is not None and title.group(1).strip(), f"{relative}: Quiz title missing")
        require(kind is not None and kind.group(1).strip() == "flag", f"{relative}: Quiz must be a Flag")
        require(answer is not None and answer.group(1) == expected["flag"], f"{relative}: Quiz answer differs from Manifest")
        require(match is not None and match.group(1).strip() == "trim", f"{relative}: Quiz match must be trim")
        require(prompt is not None and prompt.group(1).strip(), f"{relative}: Flag prompt missing")
        require(body.count(expected["flag"]) == 1, f"{relative}: Flag must appear exactly once in the Quiz answer")
        print(f"PASS: {relative} metadata, tags, Quiz and Manifest answer")

    web_dirs = sorted(p.name for p in (ROOT / "challenges/linkvortex-web").glob("*.md"))
    root_dirs = sorted(p.name for p in (ROOT / "challenges/linkvortex-root").glob("*.md"))
    require(web_dirs == ["BitByBit Hardware.md"], "Web Challenge directory must contain only its player-facing Challenge")
    require(root_dirs == ["Maintenance Window.md"], "Root Challenge directory must contain only its player-facing Challenge")
    print("PASS: LinkVortex has two standalone Challenges with exact User/Root Flag contracts")


if __name__ == "__main__":
    main()
