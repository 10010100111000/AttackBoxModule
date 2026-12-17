#!/usr/bin/env python3
"""Generate/reuse Imagery release Flags and synchronize image seeds and Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/imagery"
FLAGS_DIR = LAB / "flags"
MANIFEST_DIR = FLAGS_DIR / "releases"
LIVE_DB = LAB / "seed/live-db.json"
WEB_CHALLENGE = ROOT / "challenges/imagery-web/Image Gallery.md"
LINUX_CHALLENGE = ROOT / "challenges/imagery-linux/Charcol Backup Suite.md"
NAMES = ("web", "user", "root")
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
        if manifest.get("lab") != "imagery" or manifest.get("version") != args.version:
            raise SystemExit("Imagery release manifest Lab/version mismatch")
        if set(flags) != set(NAMES) or any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in NAMES):
            raise SystemExit("Imagery release manifest must contain three valid Flags")
        if len(set(flags.values())) != 3:
            raise SystemExit("Imagery release Flags must be distinct")
        action = "reused"
    else:
        flags = {name: new_flag() for name in NAMES}
        manifest = {
            "lab": "imagery",
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
            "locations": {
                "web": "admin-only bug_reports audit record",
                "user": "/home/mark/user.txt",
                "root": "/root/root.txt",
            },
            "notes": "Static release values are baked into the image; startup never generates or rotates Flags.",
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        (FLAGS_DIR / f"{name}.txt").write_text(flags[name] + "\n", encoding="utf-8")

    database = json.loads(LIVE_DB.read_text(encoding="utf-8"))
    report = next((item for item in database["bug_reports"] if item.get("id") == "imagery-audit-record"), None)
    if report is None:
        raise SystemExit("Imagery live seed is missing its audit report")
    details = str(report.get("details", ""))
    placeholders = details.count("__IMAGERY_WEB_FLAG__")
    if placeholders == 1:
        details = details.replace("__IMAGERY_WEB_FLAG__", flags["web"])
    else:
        found = list(re.finditer(r"TTP\{[a-z2-7]{16}\}", details))
        if len(found) != 1:
            raise SystemExit("Imagery audit record must contain one Web Flag placeholder/value")
        details = details[:found[0].start()] + flags["web"] + details[found[0].end():]
    report["details"] = details
    LIVE_DB.write_text(json.dumps(database, indent=2) + "\n", encoding="utf-8")

    sync_answers(WEB_CHALLENGE, [flags["web"]])
    sync_answers(LINUX_CHALLENGE, [flags["web"], flags["user"], flags["root"]])
    print(f"Imagery release {args.version}: {action}; three image goals and all Challenge answers synchronized.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
