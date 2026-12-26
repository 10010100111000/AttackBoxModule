#!/usr/bin/env python3
"""Generate or validate Sau's immutable User-only release and Challenge answer."""
import argparse
import base64
import json
from pathlib import Path
import re
import secrets

LAB_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[3]
FLAG_DIR = LAB_DIR / "flags"
CHALLENGE = REPO_ROOT / "challenges" / "sau-user-foothold" / "Callback Forwarder.md"


def new_flag() -> str:
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower() + "}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    version = args.version
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", version):
        raise SystemExit("version must be x.y.z")

    release = FLAG_DIR / "releases" / f"{version}.json"
    if not release.is_file():
        if args.check:
            raise SystemExit(f"missing immutable release manifest: {release}")
        release.parent.mkdir(parents=True, exist_ok=True)
        flags = {"user": new_flag()}
        release.write_text(json.dumps({
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }, indent=2) + "\n")
    else:
        data = json.loads(release.read_text())
        if data.get("version") != version:
            raise SystemExit("manifest version mismatch")
        flags = data.get("flags", {})

    if set(flags) != {"user"}:
        raise SystemExit("Sau release must contain exactly one User Flag and no Root Flag")
    flag = flags["user"]
    if not re.fullmatch(r"TTP\{[a-z2-7]{16}\}", flag):
        raise SystemExit("invalid User Flag format")

    seed = FLAG_DIR / "user.txt"
    if args.check:
        if not seed.is_file() or seed.read_text().strip() != flag:
            raise SystemExit("User Flag seed does not match immutable manifest")
        challenge = CHALLENGE.read_text()
        answers = re.findall(r'(?m)^answer: "([^"]+)"$', challenge)
        if answers != [flag]:
            raise SystemExit("Challenge answer does not match immutable User Flag")
    else:
        seed.write_text(flag + "\n")
        challenge = CHALLENGE.read_text()
        answers = re.findall(r'(?m)^answer: "[^"]+"$', challenge)
        if len(answers) != 1:
            raise SystemExit("expected exactly one Quiz answer in the Sau User Challenge")
        challenge = re.sub(r'(?m)^answer: "[^"]+"$', f'answer: "{flag}"', challenge)
        CHALLENGE.write_text(challenge)

    print(f"sau {version}: User Flag manifest, image seed and Challenge answer are synchronized")


if __name__ == "__main__":
    main()
