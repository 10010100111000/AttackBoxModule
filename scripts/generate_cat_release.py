#!/usr/bin/env python3
"""Generate Cat's immutable versioned Flag set and synchronize target seeds/Challenges."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/cat"
RELEASE_DIR = LAB / "flags/releases"
FLAG_FILES = {
    "web": LAB / "flags/web.txt",
    "user": LAB / "flags/user.txt",
    "root": LAB / "flags/root.txt",
}
CHALLENGES = {
    ROOT / "challenges/xss/cat-contest/Cat Contest.md": ("web",),
    ROOT / "challenges/linux-privilege-escalation/cat-linux/Cat Operations.md": ("user", "root"),
    ROOT / "challenges/integrated/cat-complete/Cat.md": ("web", "user", "root"),
}
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
ANSWER_RE = re.compile(r'^answer:\s*"([^"]+)"\s*$')


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 1.0.0")

    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASE_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("version") != version or set(flags) != set(FLAG_FILES):
            raise SystemExit("existing Cat release manifest is invalid")
        if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in FLAG_FILES):
            raise SystemExit("existing Cat release contains an invalid Flag")
        if len(set(flags.values())) != 3:
            raise SystemExit("Cat's Web, User and Root Flags must be distinct")
        action = "reused"
    else:
        flags = {name: new_flag() for name in FLAG_FILES}
        while len(set(flags.values())) != 3:
            flags = {name: new_flag() for name in FLAG_FILES}
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name, path in FLAG_FILES.items():
        path.write_text(flags[name] + "\n", encoding="utf-8")

    for path, stages in CHALLENGES.items():
        lines = path.read_text(encoding="utf-8").splitlines()
        stage_index = 0
        for index, line in enumerate(lines):
            if not ANSWER_RE.fullmatch(line):
                continue
            if stage_index >= len(stages):
                raise SystemExit(f"unexpected extra quiz answer in {path}")
            stage = stages[stage_index]
            lines[index] = f'answer: "{flags[stage]}"'
            stage_index += 1
        if stage_index != len(stages):
            raise SystemExit(f"expected {len(stages)} quiz answers in {path}, found {stage_index}")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Cat release {version}: {action}; three distinct versioned Flags")
    print(f"Manifest: {manifest_path.relative_to(ROOT)}")
    print("Three target seeds and all Challenge answers synchronized; values not printed.")


if __name__ == "__main__":
    main()
