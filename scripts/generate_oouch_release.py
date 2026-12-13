#!/usr/bin/env python3
"""Generate or reuse immutable Oouch Flags and synchronize Challenge answers."""
from __future__ import annotations

import argparse
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs" / "oouch"
FLAGS_DIR = LAB / "flags"
RELEASES = FLAGS_DIR / "releases"
NAMES = ("web", "user", "root")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
FLAG_RE = re.compile(r"^TTP\{[0-9a-f]{16}\}$")

LOCATIONS = {
    "web": "/opt/oouch/documents/security_review.txt",
    "user": "/home/qtc/user.txt",
    "root": "/root/root.txt",
}
PERMISSIONS = {
    "web": "Administrator-only document store; root:www-data, mode 0640",
    "user": "qtc:qtc, mode 0400",
    "root": "root:root, mode 0400",
}
CHALLENGES = {
    "oouch-web": (ROOT / "challenges/oouch-web/Oouch Web.md", ("web",)),
    "oouch-user": (ROOT / "challenges/oouch-user/Oouch User.md", ("web", "user")),
    "oouch-root": (ROOT / "challenges/oouch-root/Oouch Root.md", NAMES),
}
WRITEUP_MAPPING = {
    "oouch-web": ["web-flag"],
    "oouch-user": ["web-flag", "user-flag"],
    "oouch-root": ["web-flag", "user-flag", "root-flag"],
}


def new_flag() -> str:
    return "TTP{" + secrets.token_hex(8) + "}"


def validate_flags(flags: dict) -> None:
    if set(flags) != set(NAMES):
        raise SystemExit("Oouch release must contain exactly web, user and root Flags")
    if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in NAMES):
        raise SystemExit("Oouch release contains an invalid Flag")
    if len(set(flags.values())) != len(NAMES):
        raise SystemExit("Oouch release Flags must be distinct")


def sync_answers(path: Path, names: tuple[str, ...], flags: dict[str, str]) -> None:
    if not path.is_file():
        raise SystemExit("Missing Challenge file: " + str(path.relative_to(ROOT)))
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: oouch", content):
        raise SystemExit(str(path.relative_to(ROOT)) + ": missing lab: oouch")

    matches = []
    in_quiz = False
    body_lines = []
    body_start = 0
    offset = 0
    for line in content.splitlines(keepends=True):
        if not in_quiz and line.strip() == "~~~quiz":
            in_quiz = True
            body_lines = []
            body_start = offset + len(line)
        elif in_quiz and line.strip() == "~~~":
            body = "".join(body_lines)
            if any(item.strip() == "kind: flag" for item in body_lines):
                answers = list(re.finditer(r'(?m)^answer: "([^"]+)"', body))
                if len(answers) != 1:
                    raise SystemExit(
                        str(path.relative_to(ROOT)) + ": each Flag quiz must contain exactly one answer"
                    )
                answer = answers[0]
                matches.append((body_start + answer.start(1), body_start + answer.end(1)))
            in_quiz = False
            body_lines = []
        elif in_quiz:
            body_lines.append(line)
        offset += len(line)

    if in_quiz:
        raise SystemExit(str(path.relative_to(ROOT)) + ": unterminated quiz block")
    if len(matches) != len(names):
        raise SystemExit(
            str(path.relative_to(ROOT)) + ": expected " + str(len(names))
            + " Flag quiz answer(s), found " + str(len(matches))
        )

    values = [flags[name] for name in names]
    for (start, end), value in reversed(list(zip(matches, values))):
        content = content[:start] + value + content[end:]
    path.write_text(content, encoding="utf-8")


def verify_writeup_mapping() -> None:
    path = LAB / "writeup-challenges.json"
    mapping = json.loads(path.read_text(encoding="utf-8"))
    if mapping.get("schema_version") != 1 or mapping.get("challenges") != WRITEUP_MAPPING:
        raise SystemExit("Oouch writeup-challenges.json does not match the Challenge stage mapping")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must use numeric semver, e.g. 0.1.0")

    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / (version + ".json")
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("lab") != "oouch" or manifest.get("version") != version:
            raise SystemExit("existing Oouch release manifest has an invalid lab or version")
        validate_flags(flags)
        if manifest.get("locations") != LOCATIONS or manifest.get("permissions") != PERMISSIONS:
            raise SystemExit("existing Oouch release locations/permissions differ from the current contract")
        action = "reused"
    else:
        flags = {name: new_flag() for name in NAMES}
        while len(set(flags.values())) != len(NAMES):
            flags = {name: new_flag() for name in NAMES}
        manifest = {
            "lab": "oouch",
            "version": version,
            "format": "TTP{16-lowercase-hex}",
            "flags": flags,
            "locations": LOCATIONS,
            "permissions": PERMISSIONS,
            "stages": ["consumer_oauth_account_link", "authorization_oauth_csrf_and_ssh", "uwsgi_dbus_command_injection"],
            "notes": [
                "The Web Flag is displayed only in the administrator-only Documents page.",
                "The User Flag is readable by qtc after the OAuth resource API discloses the SSH key.",
                "The Root Flag is readable only after the uWSGI-to-D-Bus command-injection path yields target-container UID 0."
            ]
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        (FLAGS_DIR / (name + ".txt")).write_text(flags[name] + "\n", encoding="utf-8")

    for _slug, (path, names) in CHALLENGES.items():
        sync_answers(path, names, flags)
    verify_writeup_mapping()
    print("Oouch release " + version + ": " + action + "; three immutable Flags synchronized with three Challenges.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
)
    matches = []
    for block in quiz_block_re.finditer(content):
        body = block.group(1)
        if not re.search(r"(?m)^kind: flag$", body):
            continue
        answers = list(answer_re.finditer(body))
        if len(answers) != 1:
            raise SystemExit(
                str(path.relative_to(ROOT)) + ": each Flag quiz must contain exactly one answer"
            )
        answer = answers[0]
        matches.append((block.start(1) + answer.start(1), block.start(1) + answer.end(1)))

    if len(matches) != len(names):
        raise SystemExit(
            str(path.relative_to(ROOT)) + ": expected " + str(len(names))
            + " Flag quiz answer(s), found " + str(len(matches))
        )

    values = [flags[name] for name in names]
    for (start, end), value in reversed(list(zip(matches, values))):
        content = content[:start] + value + content[end:]
    path.write_text(content, encoding="utf-8")


def verify_writeup_mapping() -> None:
    path = LAB / "writeup-challenges.json"
    mapping = json.loads(path.read_text(encoding="utf-8"))
    if mapping.get("schema_version") != 1 or mapping.get("challenges") != WRITEUP_MAPPING:
        raise SystemExit("Oouch writeup-challenges.json does not match the Challenge stage mapping")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must use numeric semver, e.g. 0.1.0")

    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / (version + ".json")
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("lab") != "oouch" or manifest.get("version") != version:
            raise SystemExit("existing Oouch release manifest has an invalid lab or version")
        validate_flags(flags)
        if manifest.get("locations") != LOCATIONS or manifest.get("permissions") != PERMISSIONS:
            raise SystemExit("existing Oouch release locations/permissions differ from the current contract")
        action = "reused"
    else:
        flags = {name: new_flag() for name in NAMES}
        while len(set(flags.values())) != len(NAMES):
            flags = {name: new_flag() for name in NAMES}
        manifest = {
            "lab": "oouch",
            "version": version,
            "format": "TTP{16-lowercase-hex}",
            "flags": flags,
            "locations": LOCATIONS,
            "permissions": PERMISSIONS,
            "stages": ["consumer_oauth_account_link", "authorization_oauth_csrf_and_ssh", "uwsgi_dbus_command_injection"],
            "notes": [
                "The Web Flag is displayed only in the administrator-only Documents page.",
                "The User Flag is readable by qtc after the OAuth resource API discloses the SSH key.",
                "The Root Flag is readable only after the uWSGI-to-D-Bus command-injection path yields target-container UID 0."
            ]
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        (FLAGS_DIR / (name + ".txt")).write_text(flags[name] + "\n", encoding="utf-8")

    for _slug, (path, names) in CHALLENGES.items():
        sync_answers(path, names, flags)
    verify_writeup_mapping()
    print("Oouch release " + version + ": " + action + "; three immutable Flags synchronized with three Challenges.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
