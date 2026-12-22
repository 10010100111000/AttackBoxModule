#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAGS_DIR = ROOT / "flags"
RELEASES = FLAGS_DIR / "releases"
CHALLENGE_DIR = ROOT.parent.parent / "challenges" / "time-web"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")


def new_flag() -> str:
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode("ascii").lower().rstrip("=") + "}"


def load_manifests() -> list[tuple[tuple[int, int, int], Path, dict]]:
    found = []
    for path in RELEASES.glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        version = data.get("version")
        if not isinstance(version, str) or not VERSION_RE.fullmatch(version):
            raise SystemExit(f"invalid release version in {path}")
        found.append((tuple(int(x) for x in version.split(".")), path, data))
    return sorted(found, key=lambda item: item[0])


def validate_flags(flags: dict) -> None:
    if set(flags) != {"user"}:
        raise SystemExit("The Web-only Time Lab must define exactly one User Flag")
    if not isinstance(flags["user"], str) or not FLAG_RE.fullmatch(flags["user"]):
        raise SystemExit(f"invalid User Flag format: {flags['user']!r}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()

    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be a three-part semantic version")

    RELEASES.mkdir(parents=True, exist_ok=True)
    release_path = RELEASES / f"{args.version}.json"
    manifests = load_manifests()

    if release_path.exists():
        manifest = json.loads(release_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        old_flags = flags
    else:
        if not args.write:
            raise SystemExit(f"release {args.version} does not exist; rerun with --write")
        old_flags = manifests[-1][2].get("flags", {}) if manifests else {}
        flags = {"user": new_flag()}
        manifest = {
            "schema_version": 1,
            "lab": "htb-time",
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
            "locations": {"user": "/home/pericles/user.txt"},
            "notes": "Web-only TryToPwn release. The User Flag proves server-side execution as pericles; the retired machine's Root stage is out of scope."
        }

    validate_flags(flags)
    user_path = FLAGS_DIR / "user.txt"
    if not user_path.exists() or user_path.read_text(encoding="utf-8").strip() != flags["user"]:
        if not args.write:
            raise SystemExit("flags/user.txt does not match the release Manifest")
        user_path.write_text(flags["user"] + "\n", encoding="utf-8")

    if args.write:
        release_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        if old_flags.get("user") and old_flags["user"] != flags["user"] and CHALLENGE_DIR.is_dir():
            for challenge in CHALLENGE_DIR.glob("*.md"):
                content = challenge.read_text(encoding="utf-8")
                challenge.write_text(content.replace(old_flags["user"], flags["user"]), encoding="utf-8")

    for _, _, item in manifests:
        validate_flags(item.get("flags", {}))
    print(f"Time release {args.version}: the single User Flag matches its immutable Manifest.")


if __name__ == "__main__":
    main()
