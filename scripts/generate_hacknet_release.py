#!/usr/bin/env python3
"""Generate or verify immutable HackNet Flag releases and Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import pathlib
import re
import secrets

ROOT = pathlib.Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/hacknet"
FLAGS = LAB / "flags"
CHALLENGES = {
    ROOT / "challenges/hacknet-social/HackNet Social.md": ("user",),
    ROOT / "challenges/from-mikey-to-root/From Mikey to Root.md": ("user", "root"),
}
VERSION = re.compile(r"^(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)$")
FLAG = re.compile(r"^TTP\\{[a-z2-7]{16}\\}$")


def new_flag() -> str:
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower() + "}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not VERSION.fullmatch(args.version):
        raise SystemExit("Version must use numeric x.y.z")

    release_path = FLAGS / "releases" / f"{args.version}.json"
    if release_path.exists():
        manifest = json.loads(release_path.read_text(encoding="utf-8"))
    elif args.check:
        raise SystemExit(f"Missing immutable release: {release_path}")
    else:
        manifest = {
            "lab": "hacknet",
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": {
                "user": "TTP{m7x4q2k6v5n3p7ra}",
                "root": "TTP{r5n2k7v4m6q3xapb}"
            },
            "locations": {"user": "/home/mikey/user.txt", "root": "/root/root.txt"},
        }
        release_path.parent.mkdir(parents=True, exist_ok=True)
        release_path.write_text(json.dumps(manifest, indent=2) + "\\n", encoding="utf-8")

    flags = manifest.get("flags", {})
    if manifest.get("lab") != "hacknet" or manifest.get("version") != args.version:
        raise SystemExit("Manifest lab/version mismatch")
    if set(flags) != {"user", "root"} or len(set(flags.values())) != 2:
        raise SystemExit("Manifest must contain two distinct Flag values")
    if any(not isinstance(value, str) or not FLAG.fullmatch(value) for value in flags.values()):
        raise SystemExit("Malformed Flag value")

    for name, value in flags.items():
        path = FLAGS / f"{name}.txt"
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8").strip() != value:
                raise SystemExit(f"Image seed differs from manifest: {path}")
        else:
            path.write_text(value + "\\n", encoding="utf-8")

    for path, stages in CHALLENGES.items():
        body = path.read_text(encoding="utf-8")
        if not re.search(r"(?m)^lab: hacknet$", body):
            raise SystemExit(f"Wrong Lab binding: {path}")
        pattern = re.compile(r'(?m)^answer: "([^"]+)"$')
        answers = [flags[stage] for stage in stages]
        found = pattern.findall(body)
        if args.check:
            if found != answers:
                raise SystemExit(f"Challenge answers differ from manifest: {path}")
        else:
            if len(found) != len(answers):
                raise SystemExit(f"Expected {len(answers)} Quiz answers in {path}, found {len(found)}")
            iterator = iter(answers)
            body = pattern.sub(lambda _: 'answer: "' + next(iterator) + '"', body)
            path.write_text(body, encoding="utf-8")

    print(f"HackNet {args.version}: {'verified' if args.check else 'generated'}; two Flags and Challenge answers synchronized")


if __name__ == "__main__":
    main()
