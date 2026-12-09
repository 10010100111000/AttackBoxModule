#!/usr/bin/env python3
"""Generate immutable Horizontall User/Root Flag seeds and Manifest."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASES = ROOT / "flags" / "releases"
CHALLENGES = {
    Path(__file__).resolve().parents[3] / "challenges/horizontall-web/Horizontall API and User.md": ["user"],
    Path(__file__).resolve().parents[3] / "challenges/horizontall-root/Local Laravel Service.md": ["user", "root"],
}
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must use MAJOR.MINOR.PATCH")

    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("lab") != "horizontall" or manifest.get("version") != version:
            raise SystemExit("manifest lab/version mismatch")
        if set(flags) != {"user", "root"} or any(
            not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name])
            for name in ("user", "root")
        ) or flags["user"] == flags["root"]:
            raise SystemExit("invalid release flags")
        action = "reused"
    else:
        flags = {"user": new_flag(), "root": new_flag()}
        while flags["user"] == flags["root"]:
            flags["root"] = new_flag()
        manifest = {
            "lab": "horizontall",
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
            "locations": {
                "user": "/home/developer/user.txt",
                "root": "/root/root.txt",
            },
            "permissions": {
                "user": "developer:developer 0444",
                "root": "root:root 0400",
            },
            "notes": "Static release values are baked into the target image.",
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    (ROOT / "flags" / "user.txt").write_text(flags["user"] + "\n", encoding="utf-8")
    (ROOT / "flags" / "root.txt").write_text(flags["root"] + "\n", encoding="utf-8")

    for path, names in CHALLENGES.items():
        text = path.read_text(encoding="utf-8")
        answers = list(re.finditer(
            r'(?m)^answer: "TTP\{(?:replace-with-generated-release-flag|[a-z2-7]{16})\}"$', text
        ))
        if len(answers) != len(names):
            raise SystemExit(f"{path}: expected {len(names)} placeholders, got {len(answers)}")
        for match, name in reversed(list(zip(answers, names))):
            text = text[:match.start()] + f'answer: "{flags[name]}"' + text[match.end():]
        path.write_text(text, encoding="utf-8")

    print(f"Horizontall {version}: {action}; seeds, Manifest and Challenge answers synchronized")


if __name__ == "__main__":
    main()
