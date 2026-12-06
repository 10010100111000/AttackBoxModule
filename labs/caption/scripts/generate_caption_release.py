#!/usr/bin/env python3
"""Generate or verify Caption's immutable release flags and Challenge answers."""

from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs" / "caption"
RELEASES = LAB / "flags" / "releases"
CHALLENGES = {
    "web": ROOT / "challenges/caption-cache-poisoning/Firewall Review.md",
    "proxy": ROOT / "challenges/caption-h2c-tunnel/H2C Tunnel.md",
    "user": ROOT / "challenges/caption-file-traversal/Internal File Service.md",
    "root": ROOT / "challenges/caption-thrift-command-injection/Log Processing Service.md",
}


def new_manifest(version: str) -> dict:
    return {
        "schema_version": 1,
        "version": version,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "flags": {
            key: "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower() + "}"
            for key in ("web", "proxy", "user", "root")
        },
        "notes": (
            "Immutable Caption release. TTP added Web and Proxy checkpoints; "
            "User and Root are the Linux account boundaries."
        ),
    }


def read_challenge_answer(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(r"(?ms)^~~~quiz\s*\n.*?^~~~\s*$", text)
    if len(blocks) != 1:
        raise ValueError("%s: expected exactly one quiz block" % path)
    matches = re.findall(r'(?m)^answer:\s*"([^"]+)"\s*$', blocks[0])
    if len(matches) != 1:
        raise ValueError("%s: expected exactly one quiz answer" % path)
    return matches[0]


def update_challenge_answer(path: Path, flag: str, check: bool) -> None:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(r"(?ms)^~~~quiz\s*\n.*?^~~~\s*$")
    matches = list(pattern.finditer(text))
    if len(matches) != 1:
        raise ValueError("%s: expected exactly one quiz block" % path)

    block = matches[0].group(0)
    updated, count = re.subn(
        r'(?m)^answer:\s*".*"\s*$',
        'answer: "%s"' % flag,
        block,
        count=1,
    )
    if count != 1:
        raise ValueError("%s: quiz answer field is missing" % path)

    result = text[:matches[0].start()] + updated + text[matches[0].end():]
    if check:
        if result != text:
            raise ValueError("%s: answer is out of sync with release manifest" % path)
    else:
        path.write_text(result, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="0.1.0")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / (args.version + ".json")
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("version") != args.version:
            raise SystemExit("Manifest version does not match requested release")
    elif args.check:
        raise SystemExit("Missing release manifest: " + str(manifest_path))
    else:
        manifest = new_manifest(args.version)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    flags = manifest.get("flags", {})
    if set(flags) != set(CHALLENGES):
        raise SystemExit("Manifest must contain exactly web, proxy, user and root")

    for key, challenge_path in CHALLENGES.items():
        if not challenge_path.is_file():
            raise SystemExit("Missing Challenge: " + str(challenge_path))
        flag = flags[key]
        if not re.fullmatch(r"TTP[{][a-z2-7]{16}[}]", flag):
            raise SystemExit("Invalid Flag format for " + key + ": expected TTP{16 lowercase base32 characters}")
        flag_path = LAB / "flags" / (key + ".txt")
        if args.check:
            if not flag_path.is_file() or flag_path.read_text(encoding="utf-8").strip() != flag:
                raise SystemExit("Flag file is out of sync: " + str(flag_path))
            if read_challenge_answer(challenge_path) != flag:
                raise SystemExit("Challenge answer is out of sync: " + str(challenge_path))
        else:
            flag_path.write_text(flag + "\n", encoding="utf-8")
            update_challenge_answer(challenge_path, flag, check=False)

    print("Caption release %s %s" % (args.version, "verified" if args.check else "synchronized"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
