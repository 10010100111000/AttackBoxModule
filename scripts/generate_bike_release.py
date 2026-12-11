#!/usr/bin/env python3
"""Generate a stable, versioned random Bike root Flag and matching Challenge answer."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_FILE = ROOT / "labs/bike/flags/root.txt"
MANIFEST_DIR = ROOT / "labs/bike/flags/releases"
CHALLENGE = ROOT / "challenges/bike/Bike.md"
VERSION_RE = re.compile(
    r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$"
)
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
ANSWER_RE = re.compile(r'(?ms)^kind: flag\s*\n.*?^answer: "[^"]+"$')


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
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flag = manifest.get("flag")
        if manifest.get("version") != version or not isinstance(flag, str) or not FLAG_RE.fullmatch(flag):
            raise SystemExit("existing Bike release manifest is invalid")
        action = "reused"
    else:
        flag = new_flag()
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flag": flag,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    FLAG_FILE.write_text(flag + "\n", encoding="utf-8")
    challenge = CHALLENGE.read_text(encoding="utf-8")
    updated, count = ANSWER_RE.subn(f'answer: "{flag}"', challenge)
    if count != 1:
        raise SystemExit(f"expected exactly one Flag answer in {CHALLENGE}, found {count}")
    CHALLENGE.write_text(updated, encoding="utf-8")

    print(f"Bike release {version}: {action}; one random 80-bit Flag")
    print(f"Manifest: {manifest_path.relative_to(ROOT)}")
    print("Target root Flag and Challenge answer synchronized; value is not printed.")


if __name__ == "__main__":
    main()
)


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
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flag = manifest.get("flag")
        if manifest.get("version") != version or not isinstance(flag, str) or not FLAG_RE.fullmatch(flag):
            raise SystemExit("existing Bike release manifest is invalid")
        action = "reused"
    else:
        flag = new_flag()
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flag": flag,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    FLAG_FILE.write_text(flag + "\n", encoding="utf-8")
    challenge = CHALLENGE.read_text(encoding="utf-8")
    updated, count = ANSWER_RE.subn(f'answer: "{flag}"', challenge)
    if count != 1:
        raise SystemExit(f"expected exactly one Flag answer in {CHALLENGE}, found {count}")
    CHALLENGE.write_text(updated, encoding="utf-8")

    print(f"Bike release {version}: {action}; one random 80-bit Flag")
    print(f"Manifest: {manifest_path.relative_to(ROOT)}")
    print("Target root Flag and Challenge answer synchronized; value is not printed.")


if __name__ == "__main__":
    main()
