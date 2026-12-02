#!/usr/bin/env python3
"""Check Code Challenge layout against the actual attackbox import contract.

This intentionally verifies unpublished player-facing content; it does not
claim security exploit acceptance.
"""
from __future__ import annotations
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = {
    "challenges/code/Code.md": ("Linux Privilege Escalation", ("user", "root")),
    "challenges/code-editor/一行不差.md": ("Web Security", ("user",)),
    "challenges/code-night-shift/夜班守则.md": ("Linux Privilege Escalation", ("root",)),
}
FLAG_PATHS = {
    "user": "/home/app-production/user.txt",
    "root": "/root/root.txt",
}
FLAGS = json.loads((ROOT / "labs/code/flags/releases/0.1.0.json").read_text())["flags"]
BLOCK = re.compile(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$")
FIELD = re.compile(r"(?m)^([a-z_]+):[ \t]*(.*)$")

def main() -> None:
    for relative, (category, targets) in PAGES.items():
        path = pathlib.Path(relative)
        assert len(path.parts) == 3 and path.parts[0] == "challenges", relative
        raw = (ROOT / path).read_text()
        parts = raw.split("---", 2)
        assert len(parts) == 3 and parts[0] == "", (relative, "YAML frontmatter required")
        meta = parts[1]
        body = parts[2]
        for key in ("summary", "level", "lab", "category"):
            assert re.search(r"(?m)^" + key + r":\s*\S+", meta), (relative, key)
        assert re.search(r"(?m)^lab:\s*code\s*$", meta), relative
        assert re.search(r"(?m)^category:\s*" + re.escape(category) + r"\s*$", meta), relative
        assert re.search(r"(?m)^level:\s*(easy|medium|hard)\s*$", meta), relative
        assert not re.search(r"(?mi)^\s*(hint|提示|解题思路)\s*:", body), relative
        assert not re.search(r"(?mi)^#{1,4}\s*(提示|解题思路)", body), relative
        blocks = BLOCK.findall(body)
        assert len(blocks) == len(targets), (relative, len(blocks), len(targets))
        for block, target in zip(blocks, targets):
            fields = {name: value for name, value in FIELD.findall(block)}
            assert set(fields) == {"title", "kind", "prompt", "answer", "match"}
            assert fields["title"] == "获取 " + FLAG_PATHS[target], relative
            assert fields["kind"] == "flag" and fields["match"] == "trim", relative
            assert FLAG_PATHS[target] in block.split("answer:")[0], relative
            assert fields["answer"].strip('"') == FLAGS[target], relative
        writeup = ROOT / path.parent / "writeup.md"
        assert writeup.is_file() and len(writeup.read_text().strip()) > 100, relative
        print("PASS: parser-compatible player content and sibling writeup:", relative)
    print("PASS: Code contract; no hint fields, clear Flag target titles, 3 imported Challenges")

if __name__ == "__main__":
    main()
