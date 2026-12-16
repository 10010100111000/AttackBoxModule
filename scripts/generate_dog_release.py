#!/usr/bin/env python3
"""Immutable Dog Flag release; synchronize image seeds and bound Challenges."""
from __future__ import annotations
import argparse
import base64
import json
import pathlib
import re
import secrets

ROOT = pathlib.Path(__file__).resolve().parents[1]
FLAGS = ROOT / "labs/dog/flags"
NAMES = ("web", "user", "root")
CHALLENGES = {
    ROOT / "challenges/dog/Dog.md": NAMES,
    ROOT / "challenges/dog-blog-access/blog-access.md": ("web",),
    ROOT / "challenges/dog-user/User Access.md": ("web", "user"),
    ROOT / "challenges/dog-site-maintenance/site-maintenance.md": ("web", "user", "root"),
}
PATTERN = re.compile(r"TTP\{[a-z2-7]{16}\}\Z")

def fresh() -> str:
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower() + "}"

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    version = args.version
    if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", version):
        raise SystemExit("Version must be x.y.z")
    releases = FLAGS / "releases"
    releases.mkdir(parents=True, exist_ok=True)
    manifest = releases / (version + ".json")
    if manifest.exists():
        data = json.loads(manifest.read_text())
        if data.get("version") != version:
            raise SystemExit("Manifest version mismatch")
        values = data.get("flags", {})
    else:
        if args.check:
            raise SystemExit("Release manifest missing")
        values = {name: fresh() for name in NAMES}
        while len(set(values.values())) != 3:
            values = {name: fresh() for name in NAMES}
        manifest.write_text(json.dumps({"version": version, "flags": values}, indent=2) + "\n")
    if set(values) != set(NAMES) or len(set(values.values())) != 3 or any(
        not isinstance(flag, str) or not PATTERN.fullmatch(flag) for flag in values.values()
    ):
        raise SystemExit("Invalid Dog release")
    for name, flag in values.items():
        seed = FLAGS / (name + ".txt")
        content = flag + "\n"
        if args.check:
            if not seed.is_file() or seed.read_text() != content:
                raise SystemExit("Flag seed mismatch: " + str(seed))
        else:
            seed.write_text(content)
    for path, names in CHALLENGES.items():
        content = path.read_text()
        if not re.search(r"(?m)^lab: dog$", content):
            raise SystemExit(f"Missing lab binding: {path}")
        rx = re.compile(r'(?m)^answer: "[^"]+"$')
        if len(rx.findall(content)) != len(names):
            raise SystemExit(f"Incorrect quiz count: {path}")
        iterator = iter(names)
        updated = rx.sub(lambda _: 'answer: "' + values[next(iterator)] + '"', content)
        if args.check:
            if updated != content:
                raise SystemExit("Challenge answer mismatch: " + str(path))
        else:
            path.write_text(updated)
    print(f"Dog {version}: 3 immutable image seeds and 3 Challenge documents synchronized")

if __name__ == "__main__":
    main()
