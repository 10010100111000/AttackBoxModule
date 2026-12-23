#!/usr/bin/env python3
"""Generate versioned Mango Web/User/Root Flags and sync target seeds and Challenge Quizzes."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/htb-mango"
MANIFEST_DIR = LAB / "flags/releases"
USER_FILE = LAB / "flags/user.txt"
ROOT_FILE = LAB / "flags/root.txt"
SEED_FILE = LAB / "database/seed.js"
WEB_CHALLENGE = ROOT / "challenges/mango-web/Mango 登录验证.md"
FULL_CHALLENGE = ROOT / "challenges/mango/Mango.md"

VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
QUIZ_BLOCK_RE = re.compile(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$")
ANSWER_RE = re.compile(r'(?m)^answer:[ \t]*"([^"]+)"[ \t]*$')


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def load_flags(manifest_path: Path, version: str) -> tuple[dict, str]:
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        values = [flags.get(name) for name in ("web", "user", "root")]
        if (
            manifest.get("lab") != "htb-mango"
            or manifest.get("version") != version
            or manifest.get("format") != "TTP{16-lowercase-base32}"
            or not all(isinstance(value, str) and FLAG_RE.fullmatch(value) for value in values)
            or len(set(values)) != 3
        ):
            raise SystemExit("existing Mango release manifest is invalid")
        return manifest, "reused"

    values: list[str] = []
    while len(values) < 3:
        candidate = new_flag()
        if candidate not in values:
            values.append(candidate)
    web_flag, user_flag, root_flag = values
    manifest = {
        "schema_version": 1,
        "lab": "htb-mango",
        "version": version,
        "format": "TTP{16-lowercase-base32}",
        "flags": {"web": web_flag, "user": user_flag, "root": root_flag},
        "locations": {
            "web": "mango.users[admin].service_reference",
            "user": "/home/admin/user.txt",
            "root": "/root/root.txt",
        },
        "notes": "The Web Flag is a TryToPwn-only internal service reference. User and Root Flags occupy the original machine's natural account and root file boundaries.",
    }
    return manifest, "generated"


def sync_flag_quiz(path: Path, expected_title: str, flag: str, lab: str) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(rf"(?m)^lab:[ \t]*{re.escape(lab)}[ \t]*$", content):
        raise SystemExit(f"{path}: incorrect lab binding")

    blocks = list(QUIZ_BLOCK_RE.finditer(content))
    matching = []
    for block in blocks:
        body = block.group(1)
        kind = re.search(r"(?m)^kind:[ \t]*(question|flag)[ \t]*$", body)
        title = re.search(r"(?m)^title:[ \t]*(.*?)\s*$", body)
        if kind and kind.group(1) == "flag" and title and title.group(1) == expected_title:
            matching.append(block)

    if len(matching) != 1:
        raise SystemExit(f"{path}: expected exactly one Flag Quiz titled {expected_title!r}, found {len(matching)}")

    block = matching[0]
    if len(ANSWER_RE.findall(block.group(1))) != 1:
        raise SystemExit(f"{path}: Flag Quiz {expected_title!r} must contain exactly one quoted answer")
    updated_block, count = ANSWER_RE.subn(f'answer: "{flag}"', block.group(0), count=1)
    if count != 1:
        raise SystemExit(f"{path}: failed to synchronize Flag Quiz {expected_title!r}")
    updated = content[:block.start()] + updated_block + content[block.end():]
    path.write_text(updated, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric SemVer, e.g. 1.0.0")

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    manifest, action = load_flags(manifest_path, version)
    flags = manifest["flags"]

    seed = SEED_FILE.read_text(encoding="utf-8")
    seed, count = re.subn(
        r'(?m)^(\s*service_reference:\s*)"TTP\{[a-z2-7]{16}\}"',
        lambda match: f'{match.group(1)}"{flags["web"]}"',
        seed,
    )
    if count != 1:
        raise SystemExit(f"expected exactly one Web Flag service_reference in MongoDB seed, found {count}")

    USER_FILE.write_text(flags["user"] + "\n", encoding="utf-8")
    ROOT_FILE.write_text(flags["root"] + "\n", encoding="utf-8")
    SEED_FILE.write_text(seed, encoding="utf-8")
    sync_flag_quiz(WEB_CHALLENGE, "订单系统内部参考值", flags["web"], "htb-mango")
    sync_flag_quiz(FULL_CHALLENGE, "订单系统内部参考值", flags["web"], "htb-mango")
    sync_flag_quiz(FULL_CHALLENGE, "admin 用户目录中的证明", flags["user"], "htb-mango")
    sync_flag_quiz(FULL_CHALLENGE, "Root 权限证明", flags["root"], "htb-mango")

    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Mango release {version}: {action}; MongoDB seed, User/Root files and Challenge Flag Quizzes synchronized")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
