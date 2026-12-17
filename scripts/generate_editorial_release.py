#!/usr/bin/env python3
"""Create/reuse an immutable Editorial release and synchronize image seeds and Quiz answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/editorial"
FLAGS_DIR = LAB / "flags"
RELEASES = FLAGS_DIR / "releases"
CHALLENGE = ROOT / "challenges/editorial/出版流程安全评估.md"
NAMES = ("web", "user", "root")
FLAG_RE = re.compile(r"TTP\{[a-z2-7]{16}\}")
VERSION_RE = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
LOCATIONS = {"web": "/opt/editorial/web.txt", "user": "/home/dev/user.txt", "root": "/root/root.txt"}
PERMISSIONS = {"web": "root:root 0644", "user": "dev:dev 0640", "root": "root:root 0600"}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").lower().rstrip("=")
    return f"TTP{{{token}}}"


def read_answers() -> list[str]:
    text = CHALLENGE.read_text(encoding="utf-8")
    return re.findall(r'(?m)^answer: "([^"]+)"$', text)


def write_answers(values: dict[str, str]) -> None:
    text = CHALLENGE.read_text(encoding="utf-8")
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', text))
    if len(matches) != len(NAMES):
        raise SystemExit("Editorial Challenge must contain exactly three cumulative Flag answers")
    for match, name in reversed(list(zip(matches, NAMES))):
        text = text[:match.start(1)] + values[name] + text[match.end(1):]
    CHALLENGE.write_text(text, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("Version must use MAJOR.MINOR.PATCH")
    manifest_path = RELEASES / f"{args.version}.json"
    if not manifest_path.exists():
        if args.check:
            raise SystemExit(f"Missing immutable Editorial release: {manifest_path}")
        RELEASES.mkdir(parents=True, exist_ok=True)
        values = {name: new_flag() for name in NAMES}
        while len(set(values.values())) != len(NAMES):
            values = {name: new_flag() for name in NAMES}
        manifest = {
            "lab": "editorial",
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": values,
            "locations": LOCATIONS,
            "permissions": PERMISSIONS,
            "notes": "Immutable release values baked into the target image; runtime never generates or injects Flags."
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    values = manifest.get("flags", {})
    if manifest.get("lab") != "editorial" or manifest.get("version") != args.version:
        raise SystemExit("Editorial manifest lab/version mismatch")
    if set(values) != set(NAMES) or any(not isinstance(values.get(n), str) or not FLAG_RE.fullmatch(values[n]) for n in NAMES):
        raise SystemExit("Editorial Flag format mismatch")
    if len(set(values.values())) != len(NAMES) or manifest.get("locations") != LOCATIONS or manifest.get("permissions") != PERMISSIONS:
        raise SystemExit("Editorial manifest locations, permissions or distinct Flags mismatch")

    if args.check:
        for name in NAMES:
            if (FLAGS_DIR / f"{name}.txt").read_text(encoding="utf-8").strip() != values[name]:
                raise SystemExit(f"Editorial image seed mismatch: {name}")
        if read_answers() != [values[name] for name in NAMES]:
            raise SystemExit("Editorial Challenge answers do not match the release")
        print(f"Editorial {args.version}: manifest, image seeds and Challenge answers match")
        return

    for name in NAMES:
        (FLAGS_DIR / f"{name}.txt").write_text(values[name] + "\n", encoding="utf-8")
    write_answers(values)
    print(f"Editorial {args.version}: image seeds and Challenge answers synchronized")


if __name__ == "__main__":
    main()
