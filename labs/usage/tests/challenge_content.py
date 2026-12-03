#!/usr/bin/env python3
"""Static quality checks for the four player-facing Usage Challenges."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = json.loads(
    (ROOT / "labs/usage/flags/releases/0.1.0.json").read_text(encoding="utf-8")
)
FLAGS = MANIFEST["flags"]

CASES = {
    "challenges/startpoint/usage/Usage.md": {
        "category": "Linux Privilege Escalation",
        "level": "hard",
        "tags": ["SQLi", "File Upload", "Sudo"],
        "answers": [FLAGS["user"], FLAGS["root"]],
        "titles": ["Web foothold (User Flag)", "System privilege (Root Flag)"],
        "ports": ["TCP 80", "TCP 22"],
    },
    "challenges/sql-injection/11-usage/blind-recovery.md": {
        "category": "Web Security",
        "level": "hard",
        "tags": ["SQLi"],
        "answers": [FLAGS["database"]],
        "titles": ["Blind Recovery"],
        "ports": ["TCP 80"],
    },
    "challenges/file-security/usage/admin-avatar-upload.md": {
        "category": "Web Security",
        "level": "medium",
        "tags": ["File Upload"],
        "answers": [FLAGS["user"]],
        "titles": ["Admin Avatar Upload"],
        "ports": ["TCP 80"],
    },
    "challenges/linux-privilege-escalation/usage/7za-listfile.md": {
        "category": "Linux Privilege Escalation",
        "level": "medium",
        "tags": ["Sudo"],
        "answers": [FLAGS["root"]],
        "titles": ["Archive Maintenance"],
        "ports": ["TCP 22"],
    },
}

# Keep implementation details in the internal Lab README/Writeup, not in
# player-facing Challenge copy.
INTERNAL_DETAILS = (
    "admin_users",
    "remember_token",
    "/root/root.txt",
    "/home/dash/user.txt",
    "@listfile",
    "p7zip",
    "1.8.19",
    "dash",
    "xander",
    "admin.usage.htb",
)


def parse_frontmatter(text: str) -> tuple[str, str]:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    assert match, "Challenge must start with YAML frontmatter"
    return match.group(1), match.group(2)


def main() -> None:
    for relative, expected in CASES.items():
        text = (ROOT / relative).read_text(encoding="utf-8")
        frontmatter, body = parse_frontmatter(text)

        category = re.search(r"(?m)^category:\s*(.+)$", frontmatter)
        level = re.search(r"(?m)^level:\s*(.+)$", frontmatter)
        lab = re.search(r"(?m)^lab:\s*(.+)$", frontmatter)
        tags_block = re.search(
            r"(?ms)^tags:\s*\n((?:\s+-\s+.+\n)+)", frontmatter
        )
        assert category and category.group(1).strip() == expected["category"], relative
        assert level and level.group(1).strip() == expected["level"], relative
        assert lab and lab.group(1).strip() == "usage", relative
        assert tags_block, relative
        tags = re.findall(r"(?m)^\s+-\s+(.+)$", tags_block.group(1))
        assert tags == expected["tags"], (relative, tags)
        assert not re.search(r"(?m)^hint\s*:", text), f"Legacy hint remains: {relative}"

        answers = re.findall(r'(?m)^answer:\s*"([^"]+)"\s*$', text)
        titles = re.findall(r"(?m)^title:\s*(.+)$", text)
        assert answers == expected["answers"], (relative, answers)
        assert titles == expected["titles"], (relative, titles)

        assert "<TARGET_IP> usage.htb" in body, f"Missing target setup: {relative}"
        for port in expected["ports"]:
            assert port in body, f"Missing access port {port}: {relative}"
        assert "admin.usage.htb" not in body, f"Hidden vhost is pre-disclosed: {relative}"
        for detail in INTERNAL_DETAILS:
            assert detail.lower() not in body.lower(), (
                f"Player-facing implementation detail {detail!r} in {relative}"
            )

    admin = (ROOT / "challenges/file-security/usage/admin-avatar-upload.md").read_text(encoding="utf-8")
    archive = (ROOT / "challenges/linux-privilege-escalation/usage/7za-listfile.md").read_text(encoding="utf-8")
    assert "前置条件" in admin and "管理后台" in admin
    assert "前置条件" in archive and "SSH" in archive and "TCP 22" in archive

    print("PASS: Usage Challenge metadata, answer bindings, host setup, prerequisites and non-disclosure")


if __name__ == "__main__":
    main()
