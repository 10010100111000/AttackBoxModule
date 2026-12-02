#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import json
import secrets
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs" / "conversor"
CHALLENGES = [
    (ROOT / "challenges/file-security/conversor/Conversor Web.md", "web"),
    (ROOT / "challenges/network-services/conversor/Conversor Access.md", "user"),
    (ROOT / "challenges/linux-privilege-escalation/conversor/Conversor Root.md", "root"),
]


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower()
    return f"TTP{{{token}}}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", args.version):
        raise SystemExit("Invalid release version")

    release_dir = LAB / "flags" / "releases"
    release_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = release_dir / f"{args.version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text())
        flags = manifest["flags"]
        if manifest.get("version") != args.version:
            raise SystemExit("Manifest version mismatch")
    else:
        flags = {key: new_flag() for key in ("web", "user", "root")}
        manifest = {"version": args.version, "flags": flags}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")

    for key in ("web", "user", "root"):
        (LAB / "flags" / f"{key}.txt").write_text(flags[key] + "\n")

    for path, key in CHALLENGES:
        content = path.read_text()
        content, count = re.subn(
            r'(?m)^answer: "[^"]+"$',
            f'answer: "{flags[key]}"',
            content,
            count=1,
        )
        if count != 1:
            raise SystemExit(f"Expected one answer field in {path}")
        path.write_text(content)

    print(f"Generated/reused Conversor release {args.version}")
    for key, value in flags.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
