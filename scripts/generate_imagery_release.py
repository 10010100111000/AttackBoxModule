#!/usr/bin/env python3
"""Generate or reuse Imagery release Flags and synchronize Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/imagery"
FLAGS = LAB / "flags"
MANIFEST_DIR = FLAGS / "releases"
WEB_CHALLENGE = ROOT / "challenges/imagery-web/Image Gallery.md"
LINUX_CHALLENGE = ROOT / "challenges/imagery-linux/Charcol Backup Suite.md"
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def sync_answers(path: Path, values: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: imagery$", content):
        raise SystemExit(f"Challenge is not mapped to Imagery: {path}")
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != len(values):
        raise SystemExit(f"{path} must contain exactly {len(values)} Flag answers")
    for match, value in reversed(list(zip(matches, values))):
        content = content[:match.start(1)] + value + content[match.end(1):]
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be numeric semver, e.g. 1.0.0")
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{args.version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("version") != args.version or not all(FLAG_RE.fullmatch(flags.get(name, "")) for name in ("user", "root")):
            raise SystemExit("Imagery release manifest is invalid")
        action = "reused"
    else:
        flags = {"user": new_flag(), "root": new_flag()}
        manifest = {
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
            "locations": {"user": "/home/mark/user.txt", "root": "/root/root.txt"},
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"
    (FLAGS / "user.txt").write_text(flags["user"] + "\n", encoding="utf-8")
    (FLAGS / "root.txt").write_text(flags["root"] + "\n", encoding="utf-8")
    sync_answers(WEB_CHALLENGE, [flags["user"]])
    sync_answers(LINUX_CHALLENGE, [flags["user"], flags["root"]])
    print(f"Imagery release {args.version}: {action}; two target Flags and all Challenge answers synchronized.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
