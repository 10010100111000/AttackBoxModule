#!/usr/bin/env python3
"""Static contract for the four player-facing Usage Challenges."""
from __future__ import annotations

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "labs/usage/flags/releases/0.1.0.json"
FLAGS = json.loads(MANIFEST.read_text(encoding="utf-8"))["flags"]

CASES = {
    "challenges/11-usage/blind-recovery.md": {
        "category": "Web Security",
        "level": "hard",
        "tags": ["SQLi"],
        "answers": [FLAGS["database"]],
        "titles": ["Blind Recovery"],
        "web": True,
    },
    "challenges/usage-admin-avatar-upload/admin-avatar-upload.md": {
        "category": "Web Security",
        "level": "medium",
        "tags": ["SQLi", "Password Cracking", "File Upload"],
        "answers": [FLAGS["database"], FLAGS["user"]],
        "titles": ["Database Flag", "User Flag"],
        "web": True,
    },
    "challenges/usage/Usage.md": {
        "category": "Linux Privilege Escalation",
        "level": "hard",
        "tags": ["SQLi", "Password Cracking", "File Upload", "Credential Reuse", "SSH", "Sudo"],
        "answers": [FLAGS["database"], FLAGS["user"], FLAGS["root"]],
        "titles": ["Database Flag", "User Flag", "Root Flag"],
        "web": False,
    },
    "challenges/usage-7za-listfile/7za-listfile.md": {
        "category": "Linux Privilege Escalation",
        "level": "hard",
        "tags": ["SQLi", "Password Cracking", "File Upload", "Credential Reuse", "SSH", "Sudo"],
        "answers": [FLAGS["database"], FLAGS["user"], FLAGS["root"]],
        "titles": ["Database Flag", "User Flag", "Root Flag"],
        "web": False,
    },
}

WEB_ENTRY = "**访问入口：** `http://<TARGET_IP>:80/`"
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
    "admin.usage.trytopwn.test",
)


def fail(message: str) -> None:
    raise SystemExit("FAIL: " + message)


def main() -> None:
    if set(FLAGS) != {"database", "user", "root"}:
        fail("0.1.0 Manifest must contain exactly Database/User/Root Flags")
    if len(set(FLAGS.values())) != 3:
        fail("Database/User/Root Flags must be distinct")

    for relative, expected in CASES.items():
        path = ROOT / relative
        text = path.read_text(encoding="utf-8")
        match = re.match(r"(?s)^---\s*\n(.*?)\n---\s*\n(.*)$", text)
        if not match:
            fail(f"{relative}: missing or malformed frontmatter")
        frontmatter, body = match.groups()

        category = re.search(r"(?m)^category:\s*(.+)$", frontmatter)
        level = re.search(r"(?m)^level:\s*(.+)$", frontmatter)
        lab = re.search(r"(?m)^lab:\s*(.+)$", frontmatter)
        summary = re.search(r"(?m)^summary:\s*(.+)$", frontmatter)
        tags_block = re.search(
            r"(?ms)^tags:\s*\n((?:\s+-\s+.+\n)+)", frontmatter
        )
        if not category or category.group(1).strip() != expected["category"]:
            fail(f"{relative}: category mismatch")
        if not level or level.group(1).strip() != expected["level"]:
            fail(f"{relative}: difficulty mismatch")
        if not lab or lab.group(1).strip() != "usage":
            fail(f"{relative}: lab mapping mismatch")
        if not summary or not summary.group(1).strip():
            fail(f"{relative}: missing player-facing summary")
        if not tags_block:
            fail(f"{relative}: tags missing")
        tags = re.findall(r"(?m)^\s+-\s+(.+)$", tags_block.group(1))
        if tags != expected["tags"]:
            fail(f"{relative}: tags mismatch: {tags}")

        answers = re.findall(r'(?m)^answer:\s*"([^"]+)"\s*$', text)
        titles = re.findall(r"(?m)^title:\s*(.+)$", text)
        hints = re.findall(r"(?m)^hint:\s*\|\s*$", text)
        kinds = re.findall(r"(?m)^kind:\s*(.+)$", text)
        if answers != expected["answers"]:
            fail(f"{relative}: Flag accumulation mismatch")
        if titles != expected["titles"]:
            fail(f"{relative}: Quiz title mismatch: {titles}")
        if len(hints) != len(answers):
            fail(f"{relative}: every Flag Quiz must have one non-empty block Hint")
        if kinds != ["flag"] * len(answers):
            fail(f"{relative}: every Quiz must be a Flag question")

        player_body = body.split("~~~quiz", 1)[0]
        if expected["web"]:
            if player_body.count(WEB_ENTRY) != 1:
                fail(f"{relative}: must expose the direct IP:80 entry exactly once")
            if "<TARGET_IP> usage.trytopwn.test" not in player_body:
                fail(f"{relative}: must disclose the required initial hosts mapping")
            if "TCP 80" not in player_body:
                fail(f"{relative}: must identify the Web service port")
            if "admin.usage.trytopwn.test" in player_body:
                fail(f"{relative}: hidden admin vhost was disclosed before discovery")
        else:
            if re.search(
                r"https?://|<TARGET_IP>|usage\.trytopwn\.test|TCP\s+(?:80|22)",
                player_body,
                re.I,
            ):
                fail(f"{relative}: non-Web Challenge discloses HTTP/SSH entry details")

        for detail in INTERNAL_DETAILS:
            if detail.lower() in player_body.lower():
                fail(f"{relative}: internal implementation detail leaked: {detail}")

        if "从靶机初始状态开始" in player_body or "前置条件" in player_body:
            fail(f"{relative}: body contains internal prerequisite wording")

    print("PASS: Usage Manifest, four Challenge categories/difficulties/tags, Quiz titles, Hint counts, cumulative Flags, IP/hosts entry and non-Web disclosure")


if __name__ == "__main__":
    main()
