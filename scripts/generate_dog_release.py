#!/usr/bin/env python3
"""Generate immutable Dog release Flags and bind the two integrated objectives.

No per-start Flag generation: the release manifest, baked image seeds, and
Challenge answers must match exactly. A second run is idempotent.
"""
from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path
import re
import secrets

ROOT = Path(__file__).resolve().parents[1]
FLAG_DIR = ROOT / "labs/dog/flags"
CHALLENGE = ROOT / "challenges/integrated/dog/Dog.md"
STAGES = ("user", "root")

def new_flag() -> str:
    data = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return "TTP{" + data + "}"

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true", help="validate existing manifest, seeds and Challenge answers only")
    args = parser.parse_args()
    version = args.version
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", version):
        raise SystemExit("release version must be semver x.y.z")
    release = FLAG_DIR / "releases" / f"{version}.json"
    if not release.exists():
        if args.check:
            raise SystemExit(f"missing immutable release manifest: {release}")
        release.parent.mkdir(parents=True, exist_ok=True)
        values = {stage: new_flag() for stage in STAGES}
        release.write_text(json.dumps({"version": version, "flags": values}, indent=2) + "\n", encoding="utf-8")
    manifest = json.loads(release.read_text(encoding="utf-8"))
    flags = manifest.get("flags", {})
    if manifest.get("version") != version or set(flags) != set(STAGES):
        raise SystemExit("release manifest version or stages mismatch")
    if len(set(flags.values())) != len(STAGES) or any(
        not isinstance(flag, str) or not re.fullmatch(r"TTP\{[a-z2-7]{16}\}", flag)
        for flag in flags.values()
    ):
        raise SystemExit("release flags must be distinct and valid")
    for stage, value in flags.items():
        seed = FLAG_DIR / f"{stage}.txt"
        expected = value + "\n"
        if args.check:
            if not seed.is_file() or seed.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"image Flag seed mismatch: {seed}")
        else:
            seed.write_text(expected, encoding="utf-8")
    challenge = CHALLENGE.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: dog$", challenge):
        raise SystemExit("Challenge lab field does not point to Dog")
    matches = re.findall(r'(?m)^answer: "[^"]+"$', challenge)
    if len(matches) != len(STAGES):
        raise SystemExit("Challenge stage count mismatch")
    old = iter(matches)
    updated = re.sub(
        r'(?m)^answer: "[^"]+"$',
        lambda _: f'answer: "{flags[STAGES[matches.index(next(old))]]}"',
        challenge,
    )
    if args.check:
        if updated != challenge:
            raise SystemExit("Challenge answers do not match immutable release manifest")
    else:
        CHALLENGE.write_text(updated, encoding="utf-8")
    print(f"Dog {version}: manifest, seeds and {len(STAGES)} Challenge answers synchronized")

if __name__ == "__main__":
    main()
