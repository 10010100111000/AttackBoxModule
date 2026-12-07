#!/usr/bin/env python3
"""Validate the immutable Facts Flag release and Challenge mappings."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs/facts"
MANIFEST_DIR = LAB / "flags/releases"
CHALLENGES = {
    "web": ROOT / "challenges/facts-web/Camaleon CMS.md",
    "linux": ROOT / "challenges/facts-linux/Facter.md",
}
FLAG_RE = re.compile(r"^TTP\\{[a-z2-7]{16}\\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)$")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be semver, for example 1.0.0")

    manifest_path = MANIFEST_DIR / f"{args.version}.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    flags = manifest.get("flags", {})
    if manifest.get("lab") != "facts" or manifest.get("version") != args.version:
        raise SystemExit("Facts release manifest Lab/version mismatch")
    if set(flags) != {"user", "root"}:
        raise SystemExit("Facts requires exactly User and Root Flags")
    if any(not isinstance(value, str) or not FLAG_RE.fullmatch(value) for value in flags.values()):
        raise SystemExit("Invalid Facts Flag format")
    if len(set(flags.values())) != 2:
        raise SystemExit("Facts User and Root Flags must be different")

    for name in ("user", "root"):
        target = LAB / f"flags/{name}.txt"
        if target.read_text(encoding="utf-8").strip() != flags[name]:
            raise SystemExit(f"{name} Flag file does not match the immutable release manifest")

    for path, expected in (
        (CHALLENGES["web"], [flags["user"]]),
        (CHALLENGES["linux"], [flags["user"], flags["root"]]),
    ):
        text = path.read_text(encoding="utf-8")
        if not re.search(r"(?m)^lab: facts$", text):
            raise SystemExit(f"Challenge is not mapped to Facts: {path}")
        answers = re.findall(r'(?m)^answer: "([^"]+)"$', text)
        if answers != expected:
            raise SystemExit(f"Challenge answer mapping mismatch: {path}")

    print("PASS: immutable Facts release, target Flag files and Challenge answers agree")


if __name__ == "__main__":
    main()
