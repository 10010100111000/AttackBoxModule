#!/usr/bin/env python3
"""Generate immutable-per-version Delivery Flags and synchronize seeds/Challenges."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/delivery"
FLAG_DIR = LAB / "flags"
MANIFEST_DIR = FLAG_DIR / "releases"
FLAG_NAMES = ("web", "user", "root")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\\{[a-z2-7]{16}\\}$")
CHALLENGES = {
    "web": (ROOT / "challenges/delivery-identity/Email Identity.md", ["web"]),
    "user": (ROOT / "challenges/delivery-user/SSH Foothold.md", ["web", "user"]),
    "root": (ROOT / "challenges/delivery-root/Root Access.md", ["web", "user", "root"]),
}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def validate_flags(flags: dict[str, str]) -> None:
    if set(flags) != set(FLAG_NAMES):
        raise SystemExit("Delivery manifest must contain web, user and root Flags")
    if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in FLAG_NAMES):
        raise SystemExit("Delivery manifest contains an invalid Flag")
    if len(set(flags.values())) != len(FLAG_NAMES):
        raise SystemExit("Delivery release Flags must be distinct")


def sync_answers(path: Path, expected: list[str], check: bool) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab:\\s*delivery\\s*$", content):
        raise SystemExit(f"{path.relative_to(ROOT)} is not bound to Delivery")
    pattern = re.compile(r'(?m)^answer: "([^"]+)"$')
    matches = list(pattern.finditer(content))
    if len(matches) != len(expected):
        raise SystemExit(
            f"{path.relative_to(ROOT)}: expected {len(expected)} answers, found {len(matches)}"
        )
    actual = [match.group(1) for match in matches]
    if check:
        if actual != expected:
            raise SystemExit(f"{path.relative_to(ROOT)}: Challenge answers differ from the release manifest")
        return
    for match, value in reversed(list(zip(matches, expected))):
        content = content[:match.start(1)] + value + content[match.end(1):]
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    version = args.version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("version") != version:
            raise SystemExit("Delivery release manifest version mismatch")
        flags = manifest.get("flags")
        if not isinstance(flags, dict):
            raise SystemExit("Delivery release manifest is missing its flags object")
        validate_flags(flags)
        action = "verified" if args.check else "reused"
    elif args.check:
        raise SystemExit(f"Delivery release manifest does not exist: {manifest_path.relative_to(ROOT)}")
    else:
        flags = {name: new_flag() for name in FLAG_NAMES}
        while len(set(flags.values())) != len(FLAG_NAMES):
            flags = {name: new_flag() for name in FLAG_NAMES}
        validate_flags(flags)
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
            "stages": ["mattermost-ticket-email-verification", "ssh-maildeliverer", "root-bcrypt-reuse"],
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\\n", encoding="utf-8")
        action = "generated"

    for name in FLAG_NAMES:
        seed = FLAG_DIR / f"{name}.txt"
        if args.check:
            if not seed.is_file() or seed.read_text(encoding="utf-8") != flags[name] + "\\n":
                raise SystemExit(f"Delivery {name} image seed differs from the release manifest")
        else:
            seed.write_text(flags[name] + "\\n", encoding="utf-8")

    for _stage, (challenge_path, names) in CHALLENGES.items():
        sync_answers(challenge_path, [flags[name] for name in names], args.check)

    print(f"Delivery release {version}: {action}; three image seeds and all cumulative Challenge answers synchronized")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
