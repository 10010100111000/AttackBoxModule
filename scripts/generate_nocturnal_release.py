#!/usr/bin/env python3
"""Generate versioned Nocturnal Flags and synchronize all four Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/nocturnal"
MANIFEST_DIR = LAB / "flags/releases"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
CHALLENGES = {
    "web_idor": ROOT / "challenges/nocturnal-file-access/Nocturnal File Access.md",
    "web_rce": ROOT / "challenges/nocturnal-backup/Nocturnal Backup.md",
    "user": ROOT / "challenges/nocturnal-ssh/Nocturnal SSH.md",
    "root": ROOT / "challenges/nocturnal-ispconfig/Nocturnal ISPConfig.md",
}
SEEDS = {
    "web_idor": LAB / "flags/web-idor.txt",
    "web_rce": LAB / "flags/web-rce.txt",
    "user": LAB / "flags/user.txt",
    "root": LAB / "flags/root.txt",
}
CUMULATIVE_FLAGS = {
    "web_idor": ("web_idor",),
    "web_rce": ("web_idor", "web_rce"),
    "user": ("web_idor", "web_rce", "user"),
    "root": ("web_idor", "web_rce", "user", "root"),
}

def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    names = tuple(CHALLENGES)
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("version") != version or set(flags) != set(names):
            raise SystemExit("existing Nocturnal manifest has invalid version or Flag set")
        if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in names):
            raise SystemExit("existing Nocturnal release contains an invalid Flag")
        if len(set(flags.values())) != len(names):
            raise SystemExit("Nocturnal release Flags must all be distinct")
        action = "reused"
    else:
        flags = {name: new_flag() for name in names}
        while len(set(flags.values())) != len(names):
            flags = {name: new_flag() for name in names}
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name, path in SEEDS.items():
        path.write_text(flags[name] + "\n", encoding="utf-8")

    for name, path in CHALLENGES.items():
        challenge = path.read_text(encoding="utf-8")
        expected = [flags[item] for item in CUMULATIVE_FLAGS[name]]
        answers = re.findall(r'(?m)^answer: "([^"]+)"

    print(f"Nocturnal release {version}: {action}; four distinct Flag seeds and Challenge answers synchronized")

if __name__ == "__main__":
    main()
, challenge)
        if answers != expected or "lab: nocturnal" not in challenge:
            raise SystemExit(
                f"{name} Challenge must map to Lab nocturnal and contain cumulative Flags "
                f"{CUMULATIVE_FLAGS[name]} in order"
            )
        answer_iter = iter(expected)
        updated, count = re.subn(
            r'(?m)^answer: "[^"]+"

    print(f"Nocturnal release {version}: {action}; four distinct Flag seeds and Challenge answers synchronized")

if __name__ == "__main__":
    main()
,
            lambda _match: f'answer: "{next(answer_iter)}"',
            challenge,
        )
        if count != len(expected):
            raise SystemExit(f"could not synchronize cumulative {name} Challenge answers")
        path.write_text(updated, encoding="utf-8")

    print(f"Nocturnal release {version}: {action}; four distinct Flag seeds and Challenge answers synchronized")

if __name__ == "__main__":
    main()
