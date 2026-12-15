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
    ROOT / "challenges/hacknet-web/Community Portal.md": ("web",),
    ROOT / "challenges/hacknet-social/HackNet Social.md": ("web", "user"),
    ROOT / "challenges/from-mikey-to-root/From Mikey to Root.md": (
        "web", "user", "sandy", "backup", "root"
    ),
}
FLAG_NAMES = ("web", "user", "sandy", "backup", "root")
LEGACY_FLAG_NAMES = ("user", "root")
VERSION = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
FLAG = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
LOCATIONS = {
    "web": "SocialUser.moderation_note for backdoor_bandit, exposed by the likes template",
    "user": "/home/mikey/user.txt",
    "sandy": "/home/sandy/.local/share/.cache/assessment.marker",
    "backup": "Message 53 in backup02.sql.gpg after decrypting the historical snapshot",
    "root": "/root/root.txt",
}
PERMISSIONS = {
    "web": "Root-only seed metadata; the value is persisted in the application database",
    "user": "root:mikey 0640",
    "sandy": "sandy:sandy 0400; parent directories are private to Sandy",
    "backup": "Encrypted in backup02.sql.gpg; the value is visible after decrypting the snapshot",
    "root": "root:root 0600",
}


def new_flag() -> str:
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower() + "}"


def create_manifest(version: str) -> dict:
    previous_path = FLAGS / "releases" / "0.1.0.json"
    previous = json.loads(previous_path.read_text(encoding="utf-8"))
    old_flags = previous.get("flags", {})
    return {
        "lab": "hacknet",
        "version": version,
        "format": "TTP{16-lowercase-base32}",
        "flags": {
            "web": new_flag(),
            "user": old_flags["user"],
            "sandy": new_flag(),
            "backup": new_flag(),
            "root": old_flags["root"],
        },
        "locations": LOCATIONS,
        "permissions": PERMISSIONS,
        "notes": (
            f"Version {version} preserves the original User and Root Flag values and adds "
            "three immutable learning-checkpoint Flags. Stage markers are delivered "
            "through the real application record, Sandy's private home metadata and encrypted SQL archive."
        ),
    }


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
        manifest = create_manifest(args.version)
        release_path.parent.mkdir(parents=True, exist_ok=True)
        release_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    flags = manifest.get("flags", {})
    expected_names = LEGACY_FLAG_NAMES if args.version == "0.1.0" else FLAG_NAMES
    if manifest.get("lab") != "hacknet" or manifest.get("version") != args.version:
        raise SystemExit("Manifest lab/version mismatch")
    if set(flags) != set(expected_names) or len(set(flags.values())) != len(expected_names):
        raise SystemExit(f"Manifest must contain {len(expected_names)} distinct Flag values")
    if any(not isinstance(value, str) or not FLAG.fullmatch(value) for value in flags.values()):
        raise SystemExit("Malformed Flag value")

    if args.version != "0.1.0":
        previous = json.loads((FLAGS / "releases" / "0.1.0.json").read_text(encoding="utf-8"))
        if flags["user"] != previous["flags"]["user"] or flags["root"] != previous["flags"]["root"]:
            raise SystemExit("The existing User and Root Flag values must remain immutable across releases")
        if manifest.get("locations") != LOCATIONS or manifest.get("permissions") != PERMISSIONS:
            raise SystemExit("Manifest checkpoint locations or permissions differ from the release definition")

    for name, value in flags.items():
        path = FLAGS / f"{name}.txt"
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8").strip() != value:
                raise SystemExit(f"Image/seed value differs from manifest: {path}")
        else:
            path.write_text(value + "\n", encoding="utf-8")

    if args.version != "0.1.0":
        seed_path = LAB / "config/seed.json"
        seed = json.loads(seed_path.read_text(encoding="utf-8"))
        mikey = next((item for item in seed["users"] if item["username"] == "backdoor_bandit"), None)
        if mikey is None:
            raise SystemExit("Mikey seed account is missing")
        if args.check:
            if mikey.get("moderation_note", "") != flags["web"]:
                raise SystemExit("Mikey's internal moderation note differs from the Web Flag manifest")
        else:
            mikey["moderation_note"] = flags["web"]
            seed_path.write_text(json.dumps(seed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

        dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
        archive_script = (LAB / "scripts/setup-archives.sh").read_text(encoding="utf-8")
        required_docker_lines = (
            "COPY flags/sandy.txt /root/.hacknet-sandy-flag",
            "COPY flags/backup.txt /root/.hacknet-backup-flag",
        )
        if any(line not in dockerfile for line in required_docker_lines):
            raise SystemExit("Dockerfile does not bake the Sandy and backup checkpoint seeds into their intended locations")
        if "BACKUP_STAGE_FLAG" not in archive_script:
            raise SystemExit("Archive setup does not consume the encrypted-backup checkpoint seed")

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

    print(
        f"HackNet {args.version}: {'verified' if args.check else 'generated'}; "
        f"{len(expected_names)} Flags and Challenge answers synchronized"
    )


if __name__ == "__main__":
    main()
