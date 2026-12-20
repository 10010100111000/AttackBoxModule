#!/usr/bin/env python3
"""Generate or read-only verify versioned Inject Flags and Challenge answers."""
from __future__ import annotations
import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_FILE = ROOT / "labs/inject/flags/user.txt"
MANIFEST_DIR = ROOT / "labs/inject/flags/releases"
CHALLENGE = ROOT / "challenges/inject-spring-function/Cloud Storage RCE.md"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
ANSWER_RE = re.compile(r'(?m)^answer: "TTP\{[a-z2-7]{16}\}"$')

def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true", help="verify existing files without writing or generating Flags")
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")

    if not args.check:
        MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flag = manifest.get("flag")
        if manifest.get("version") != version or not isinstance(flag, str) or not FLAG_RE.fullmatch(flag):
            raise SystemExit("existing Inject release manifest is invalid")
        action = "reused"
    elif args.check:
        raise SystemExit(f"missing Inject release manifest: {manifest_path.relative_to(ROOT)}")
    else:
        flag = new_flag()
        manifest = {"version": version, "format": "TTP{16-lowercase-base32}", "flag": flag}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    challenge_text = CHALLENGE.read_text(encoding="utf-8")
    updated, count = ANSWER_RE.subn(f'answer: "{flag}"', challenge_text)
    if count != 1:
        raise SystemExit(f"expected exactly one valid Flag answer in {CHALLENGE}, found {count}")
    if args.check:
        if not FLAG_FILE.is_file() or FLAG_FILE.read_text(encoding="utf-8") != flag + "\n":
            raise SystemExit("Inject image Flag seed is out of sync")
        if updated != challenge_text:
            raise SystemExit("Inject Challenge answer is out of sync")
        print(f"Inject {version}: verified; Manifest, image seed and Challenge answer match")
        return

    FLAG_FILE.parent.mkdir(parents=True, exist_ok=True)
    FLAG_FILE.write_text(flag + "\n", encoding="utf-8")
    CHALLENGE.write_text(updated, encoding="utf-8")

    print(f"Inject release {version}: {action}; one random 80-bit Flag")
    print(f"Manifest: {manifest_path.relative_to(ROOT)}")
    print("Target seed and Challenge answer synchronized; Flag value is not printed.")

if __name__ == "__main__":
    main()
