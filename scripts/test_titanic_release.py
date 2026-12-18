#!/usr/bin/env python3
"""Validate Titanic 0.2.0 immutable Flags, archive data and Challenge bindings."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/titanic"
VERSION = "0.2.0"
NAMES = ("archive", "gitea", "user", "root")
CHALLENGES = {
    "titanic-booking": ("challenges/titanic-booking/PassengerManifest.md", ("archive",)),
    "titanic-engineering": ("challenges/titanic-engineering/PrivateLedger.md", ("archive", "gitea")),
    "titanic-web": ("challenges/titanic-web/DeveloperAccount.md", ("archive", "gitea", "user")),
    "titanic-linux": ("challenges/titanic-linux/LastDeparture.md", ("archive", "gitea", "user", "root")),
}
FRONTMATTER = {
    "titanic-booking": ("Web Security", "easy", ["Path Traversal"], True),
    "titanic-engineering": ("Web Security", "easy", ["Path Traversal", "Gitea", "SQLite", "Authentication"], True),
    "titanic-web": ("Linux Fundamentals", "easy", ["Path Traversal", "Gitea", "SQLite", "Password Cracking", "Credential Reuse", "SSH"], False),
    "titanic-linux": ("Linux Privilege Escalation", "easy", ["Password Cracking", "Credential Reuse", "SSH", "Cron", "ImageMagick", "CVE-2024-41817", "Shared Library Hijacking"], False),
}
WEB_ENTRY = "**访问入口：** " + chr(96) + "http://<靶机 IP>:80/" + chr(96)
LOCATIONS = {
    "archive": "/var/backups/titanic/booking-archive.json: bookings[].reconciliation_reference",
    "gitea": "private Gitea repository developer/ops-runbook:runbooks/incident-response.md",
    "user": "/home/developer/user.txt",
    "root": "/root/root.txt",
}
PERMISSIONS = {
    "archive": "root:www-data 0440; parent directory root:www-data 0750",
    "gitea": "private Gitea repository; repository storage parent developer:developer 0750",
    "user": "developer:developer 0400",
    "root": "root:root 0400",
}
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")


def fail(message):
    raise SystemExit("Titanic release validation failed: " + message)


def extract_quiz_blocks(content):
    blocks = []
    current = None
    for line in content.splitlines():
        if line == "~~~quiz":
            if current is not None:
                fail("nested Quiz block")
            current = []
        elif line == "~~~" and current is not None:
            blocks.append(current)
            current = None
        elif current is not None:
            current.append(line)
    if current is not None:
        fail("unterminated Quiz block")
    return blocks


def validate_challenge(slug, relative, names, flags):
    challenge = ROOT / relative
    if not challenge.is_file():
        fail("missing Challenge " + slug)
    content = challenge.read_text(encoding="utf-8")
    front = re.match(r"(?s)^---\\s*\\n(.*?)\\n---\\s*\\n(.*)$", content)
    if not front:
        fail(slug + " front matter is missing or malformed")
    metadata, body = front.groups()
    if not re.search(r"(?m)^lab: titanic$", metadata):
        fail(slug + " is not bound to Titanic")
    expected_category, expected_level, expected_tags, web_entry = FRONTMATTER[slug]
    category = re.search(r"(?m)^category:\\s*(.+)$", metadata)
    level = re.search(r"(?m)^level:\\s*(.+)$", metadata)
    tags_block = re.search(r"(?ms)^tags:\\s*\\n((?:[ \\t]+-\\s+.+\\n?)+)", metadata)
    if not category or category.group(1).strip() != expected_category:
        fail(slug + " category differs from the reviewed learning objective")
    if not level or level.group(1).strip() != expected_level:
        fail(slug + " difficulty differs from the reviewed level")
    if not tags_block:
        fail(slug + " tags are missing")
    tags = re.findall(r"(?m)^[ \\t]+-\\s+(.+)$", tags_block.group(1))
    if tags != expected_tags:
        fail(slug + " tags differ from the reviewed taxonomy")
    player_body = body.split("~~~quiz", 1)[0]
    if web_entry:
        if player_body.count(WEB_ENTRY) != 1:
            fail(slug + " must expose the direct IP:80 Web entry exactly once")
    else:
        if "**访问入口：**" in player_body or "http://" in player_body or "https://" in player_body:
            fail(slug + " is non-Web and must not disclose an HTTP URL or Host mapping")
    for internal_phrase in ("从全新实例开始", "不依赖上一题会话", "不依赖上一题 Flag", "不依赖上一题的会话"):
        if internal_phrase in player_body:
            fail(slug + " contains internal E2E instructions instead of player-facing task text")

    blocks = extract_quiz_blocks(content)
    if len(blocks) != len(names):
        fail(slug + " Quiz count differs from its Flag objectives")

    answers = []
    for index, block in enumerate(blocks, start=1):
        if "kind: flag" not in block:
            fail(slug + " Quiz " + str(index) + " must submit a Flag")

        answer_lines = [line for line in block if line.startswith("answer: ")]
        if len(answer_lines) != 1:
            fail(slug + " Quiz " + str(index) + " must contain exactly one answer")
        raw_answer = answer_lines[0][len("answer: "):]
        quote = chr(34)
        if not (raw_answer.startswith(quote) and raw_answer.endswith(quote)):
            fail(slug + " Quiz " + str(index) + " answer must be quoted")
        answers.append(raw_answer[1:-1])

        try:
            hint_index = block.index("hint: |")
        except ValueError:
            fail(slug + " Quiz " + str(index) + " is missing its Hint")
        hint_lines = []
        for line in block[hint_index + 1:]:
            if line and not line[0].isspace():
                break
            hint_lines.append(line.strip())
        if not any(hint_lines):
            fail(slug + " Quiz " + str(index) + " has an empty Hint")

    if answers != [flags[name] for name in names]:
        fail(slug + " answer list differs from manifest")


def main():
    path = LAB / "flags/releases" / (VERSION + ".json")
    if not path.is_file():
        fail("missing versioned release manifest")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    flags = manifest.get("flags", {})
    if manifest.get("lab") != "titanic" or manifest.get("version") != VERSION:
        fail("manifest Lab/version mismatch")
    if set(flags) != set(NAMES):
        fail("manifest Flag set is invalid")
    if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in NAMES):
        fail("manifest Flag format is invalid")
    if len(set(flags.values())) != len(NAMES):
        fail("release Flags must be distinct")
    if manifest.get("locations") != LOCATIONS or manifest.get("permissions") != PERMISSIONS:
        fail("manifest locations or permissions differ from the current contract")

    baseline = json.loads((LAB / "flags/releases/0.1.0.json").read_text(encoding="utf-8"))
    if flags["user"] != baseline["flags"]["user"] or flags["root"] != baseline["flags"]["root"]:
        fail("expanded release must preserve the original User and Root Flag values")

    for name in NAMES:
        flag_file = LAB / "flags" / (name + ".txt")
        if not flag_file.is_file() or flag_file.read_text(encoding="utf-8").strip() != flags[name]:
            fail("baked " + name + " Flag differs from manifest")

    archive = json.loads((LAB / "private/booking-archive.json").read_text(encoding="utf-8"))
    references = [item.get("reconciliation_reference") for item in archive.get("bookings", [])]
    if flags["archive"] not in references:
        fail("booking archive does not contain the Archive Flag as a reconciliation reference")

    for slug, (relative, names) in CHALLENGES.items():
        validate_challenge(slug, relative, names, flags)

    print("PASS: Titanic 0.2.0 four-Flag manifest, protected archive data and Challenge answers are consistent.")
    print("PASS: all four Challenges contain a non-empty Hint for every Flag Quiz.")
    print("PASS: 0.1.0 User and Root Flag values are unchanged.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
