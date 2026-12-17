#!/usr/bin/env python3
"""Create or verify an immutable Outbound Flag release and progressive Challenge answers."""

from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
LAB_ROOT = REPO_ROOT / "labs" / "outbound"
FLAG_KEYS = ("web", "mail", "user", "root")
CHALLENGES = {
    "outbound-web": ("challenges/outbound-web/Outbound Webmail.md", ("web",), "web"),
    "outbound-mail": ("challenges/outbound-mail/Outbound Mailbox.md", ("web", "mail"), "web"),
    "outbound-user": ("challenges/outbound-user/Outbound SSH.md", ("web", "mail", "user"), "nonweb"),
    "outbound-root": ("challenges/outbound-root/Outbound Root.md", ("web", "mail", "user", "root"), "nonweb"),
}
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
QUIZ_RE = re.compile(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$")
ANSWER_RE = re.compile(r"(?m)^answer:[ \t]*.*$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def release_path(version: str) -> Path:
    return LAB_ROOT / "flags" / "releases" / f"{version}.json"


def load_release(version: str) -> dict:
    path = release_path(version)
    if not path.exists():
        raise SystemExit(f"Missing Flag release: {path.relative_to(REPO_ROOT)}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("version") != version:
        raise SystemExit("Flag release version mismatch")
    flags = data.get("flags", {})
    if set(flags) != set(FLAG_KEYS):
        raise SystemExit("Flag release must define exactly web, mail, user and root")
    values = [flags[key] for key in FLAG_KEYS]
    if any(not isinstance(value, str) or not FLAG_RE.fullmatch(value) for value in values):
        raise SystemExit("Flag release contains an invalid value")
    if len(set(values)) != len(values):
        raise SystemExit("Flag values must be unique")
    return data


def create_release(version: str) -> dict:
    path = release_path(version)
    if path.exists():
        return load_release(version)
    data = {
        "version": version,
        "format": "TTP{16 lowercase base32 characters}",
        "flags": {key: new_flag() for key in FLAG_KEYS},
        "stages": [
            "roundcube-authenticated-rce",
            "jacob-mailbox-access",
            "ssh-user",
            "below-root",
        ],
        "notes": [
            "web and mail are TryToPwn teaching extensions, not original HTB flags.",
            "user and root preserve the original HTB completion boundaries.",
        ],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return data


def sync_challenge(path: Path, expected_keys: tuple[str, ...], entry_kind: str, flags: dict, check: bool) -> None:
    if not path.exists():
        raise SystemExit(f"Missing Challenge: {path.relative_to(REPO_ROOT)}")
    source = path.read_text(encoding="utf-8")
    front = re.match(r"\A---\s*\n(.*?)\n---\s*\n(.*)\Z", source, re.S)
    if front is None:
        raise SystemExit(f"{path.relative_to(REPO_ROOT)}: invalid Challenge frontmatter")
    frontmatter, body = front.groups()
    for field in ("category:", "tags:", "summary:", "level:", "lab: outbound"):
        if field not in frontmatter:
            raise SystemExit(f"{path.relative_to(REPO_ROOT)}: missing {field} metadata")
    brief = body.split("~~~quiz", 1)[0]
    if entry_kind == "web":
        if "http://mail.outbound.test/" not in brief or "将靶机 IP 映射到" not in brief:
            raise SystemExit(f"{path.relative_to(REPO_ROOT)}: missing explicit Webmail entry or host mapping")
    elif re.search(r"https?://|mail\\.outbound\\.test|映射到靶机 IP|SSH 服务.{0,20}:\\d+", brief, re.I):
        raise SystemExit(f"{path.relative_to(REPO_ROOT)}: non-Web Challenge must not disclose an HTTP/SSH entry or Host")
    if re.search(r"完成前置|接续上一题|前一阶段|你已经取得|依赖于其他 Challenge|依赖上一道 Challenge|从全新靶机|从新靶机", brief):
        raise SystemExit(f"{path.relative_to(REPO_ROOT)}: remove internal Challenge dependency/acceptance wording")
    matches = list(QUIZ_RE.finditer(source))
    if len(matches) != len(expected_keys):
        raise SystemExit(f"{path.relative_to(REPO_ROOT)}: expected {len(expected_keys)} quiz blocks, found {len(matches)}")

    pieces = []
    cursor = 0
    for index, match in enumerate(matches):
        block = match.group(1)
        expected = f'answer: "{flags[expected_keys[index]]}"'
        if not re.search(r"(?m)^kind:[ \t]*flag[ \t]*$", block):
            raise SystemExit(f"{path.relative_to(REPO_ROOT)}: quiz {index + 1} is not a Flag quiz")
        if not re.search(r"(?m)^prompt:[ \t]*\|[ \t]*$", block):
            raise SystemExit(f"{path.relative_to(REPO_ROOT)}: quiz {index + 1} has no prompt")
        if not re.search(r"(?m)^match:[ \t]*trim[ \t]*$", block):
            raise SystemExit(f"{path.relative_to(REPO_ROOT)}: quiz {index + 1} must use trim")
        if not re.search(r"(?m)^hint:[ \t]*\|[ \t]*$", block):
            raise SystemExit(f"{path.relative_to(REPO_ROOT)}: quiz {index + 1} is missing a progressive Hint")
        answer_match = ANSWER_RE.search(block)
        if answer_match is None:
            raise SystemExit(f"{path.relative_to(REPO_ROOT)}: quiz {index + 1} has no answer field")
        if check and answer_match.group(0).strip() != expected:
            raise SystemExit(f"{path.relative_to(REPO_ROOT)}: quiz {index + 1} answer differs from Flag release")
        updated = ANSWER_RE.sub(expected, block, count=1)
        pieces.append(source[cursor:match.start(1)])
        pieces.append(updated)
        cursor = match.end(1)
    pieces.append(source[cursor:])
    result = "".join(pieces)
    if not check and result != source:
        path.write_text(result, encoding="utf-8")


def sync_seed_files(flags: dict, check: bool) -> None:
    for key in FLAG_KEYS:
        path = LAB_ROOT / "flags" / f"{key}.txt"
        expected = flags[key] + "\n"
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"Flag seed mismatch: {path.relative_to(REPO_ROOT)}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(expected, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", default="0.1.0")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", args.version):
        raise SystemExit("Version must use MAJOR.MINOR.PATCH")
    release = load_release(args.version) if args.check else create_release(args.version)
    flags = release["flags"]
    sync_seed_files(flags, args.check)
    for relative, keys, entry_kind in CHALLENGES.values():
        sync_challenge(REPO_ROOT / relative, keys, entry_kind, flags, args.check)
    print(f"Outbound Flag release {args.version}: {'verified' if args.check else 'generated/synchronized'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
