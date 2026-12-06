#!/usr/bin/env python3
"""Generate a versioned Oouch flag release and synchronized flag files."""
import argparse
import json
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs" / "oouch"


def flag():
    return "TTP{" + secrets.token_hex(8) + "}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()

    flags = {"web": flag(), "user": flag(), "root": flag()}
    while len(set(flags.values())) != len(flags):
        flags = {"web": flag(), "user": flag(), "root": flag()}

    locations = {
        "web": "/opt/oouch/documents/security_review.txt",
        "user": "/home/qtc/user.txt",
        "root": "/root/root.txt",
    }
    manifest = {
        "lab": "oouch",
        "version": args.version,
        "format": "TTP{16-lowercase-hex}",
        "flags": flags,
        "locations": locations,
        "permissions": {
            "web": "Administrator-only document store",
            "user": "qtc:qtc, mode 0400",
            "root": "root:root, mode 0400",
        },
    }

    releases = LAB / "flags" / "releases"
    releases.mkdir(parents=True, exist_ok=True)
    (releases / (args.version + ".json")).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (LAB / "flags" / "web.txt").write_text(flags["web"] + "\n", encoding="utf-8")
    (LAB / "flags" / "user.txt").write_text(flags["user"] + "\n", encoding="utf-8")
    (LAB / "flags" / "root.txt").write_text(flags["root"] + "\n", encoding="utf-8")

    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
