#!/usr/bin/env python3
"""Generate immutable Shared Flags and synchronize target seeds with Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/shared"
FLAGS_DIR = LAB / "flags"
RELEASES = FLAGS_DIR / "releases"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
NAMES = ("web", "user", "root")
CHALLENGES = {
    "shared": (ROOT / "challenges/integrated/shared/Shared.md", ("web", "user", "root")),
    "shared-cookie": (ROOT / "challenges/sql-injection/shared-cookie/Checkout Cookie Injection.md", ("web",)),
    "shared-ipython": (ROOT / "challenges/linux-privilege-escalation/shared-ipython/IPython Scheduled Startup.md", ("web", "user")),
    "shared-redis": (ROOT / "challenges/linux-privilege-escalation/shared-redis/Redis Lua Sandbox Escape.md", ("web", "user", "root")),
}
WRITEUP_MAPPING = {
    "shared": ["web-flag", "user-flag", "root-flag"],
    "shared-cookie": ["web-flag"],
    "shared-ipython": ["web-flag", "user-flag"],
    "shared-redis": ["web-flag", "user-flag", "root-flag"],
}
LOCATIONS = {
    "web": "checkout.challenge_flag where name='web' (TryToPwn addition)",
    "user": "/home/dan_smith/user.txt",
    "root": "/root/root.txt",
}
PERMISSIONS = {
    "web": "checkout_app SELECT; value is rendered by the vulnerable checkout query",
    "user": "dan_smith:dan_smith 0400",
    "root": "root:root 0400",
}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def sync_answers(path: Path, expected: list[str]) -> None:
    if not path.is_file():
        raise SystemExit(f"Missing Challenge file: {path}")
    content = path.read_text(encoding="utf-8")
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != len(expected) or not re.search(r"(?m)^lab: shared$", content):
        raise SystemExit(f"{path}: expected {len(expected)} answer(s) and lab: shared")
    for match, value in reversed(list(zip(matches, expected))):
        content = content[:match.start(1)] + value + content[match.end(1):]
    path.write_text(content, encoding="utf-8")


def verify_writeup_mapping() -> None:
    path = LAB / "writeup-challenges.json"
    mapping = json.loads(path.read_text(encoding="utf-8"))
    if mapping.get("schema_version") != 1 or mapping.get("challenges") != WRITEUP_MAPPING:
        raise SystemExit("Shared writeup-challenges.json does not match the four Challenge stage mappings")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must use numeric semver, e.g. 0.1.0")

    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("lab") != "shared" or manifest.get("version") != version or set(flags) != set(NAMES):
            raise SystemExit("existing Shared release manifest has an invalid lab, version or Flag set")
        if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in NAMES):
            raise SystemExit("existing Shared release contains an invalid Flag")
        if len(set(flags.values())) != len(NAMES):
            raise SystemExit("all three Shared Flags must be distinct")
        if manifest.get("locations") != LOCATIONS or manifest.get("permissions") != PERMISSIONS:
            raise SystemExit("existing Shared release locations/permissions differ from the current contract")
        action = "reused"
    else:
        flags = {name: new_flag() for name in NAMES}
        while len(set(flags.values())) != len(NAMES):
            flags = {name: new_flag() for name in NAMES}
        manifest = {
            "lab": "shared",
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
            "locations": LOCATIONS,
            "permissions": PERMISSIONS,
            "stages": ["checkout_sqli", "ipython_startup", "redis_lua_sandbox_escape"],
            "notes": [
                "The Web Flag is a TryToPwn teaching addition in checkout.challenge_flag.",
                "User and Root are file-based objectives in the same target container.",
                "The original /root/c.sh source is unavailable; the observed five-second cleanup behavior is reconstructed."
            ]
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        (FLAGS_DIR / f"{name}.txt").write_text(flags[name] + "\n", encoding="utf-8")

    for _slug, (path, names) in CHALLENGES.items():
        sync_answers(path, [flags[name] for name in names])
    verify_writeup_mapping()
    print(f"Shared release {version}: {action}; three distinct baked Flags synchronized with four Challenges")


if __name__ == "__main__":
    main()
