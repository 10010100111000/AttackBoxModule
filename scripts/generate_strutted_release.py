#!/usr/bin/env python3
"""Generate or reuse an immutable Strutted release and sync image seeds and Quiz answers."""
import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/strutted"
FLAGS = LAB / "flags"
RELEASES = FLAGS / "releases"
CHALLENGES = {
    "strutted-web": (ROOT / "challenges/strutted-web/Strutted Web.md", ["web"]),
    "strutted-user": (ROOT / "challenges/strutted-user/SSH Foothold.md", ["web", "user"]),
    "strutted-linux": (ROOT / "challenges/strutted-linux/Strutted Linux.md", ["web", "user", "root"]),
}
NAMES = ("web", "user", "root")
FLAG_RE = re.compile(r"TTP\{[a-z2-7]{16}\}")
VERSION_RE = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
LOCATIONS = {
    "web": "SQLite /var/lib/strutted/data/url_mappings.db, table APP_CONFIG, key web_flag",
    "user": "/home/james/user.txt",
    "root": "/root/root.txt",
}
PERMISSIONS = {
    "web": "tomcat:tomcat; database directory 0750 and database file 0640",
    "user": "james:james 0600",
    "root": "root:root 0600",
}


def new_flag():
    value = base64.b32encode(secrets.token_bytes(10)).decode("ascii").lower().rstrip("=")
    return "TTP{" + value + "}"


def challenge_answers(path, expected):
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: strutted$", content):
        raise SystemExit(f"Missing strutted Lab binding in {path}")
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != expected:
        raise SystemExit(f"{path} must contain {expected} Flag answers")
    return [match.group(1) for match in matches]


def sync_challenge(path, values):
    content = path.read_text(encoding="utf-8")
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != len(values):
        raise SystemExit(f"Unexpected Quiz count in {path}")
    for match, value in reversed(list(zip(matches, values))):
        content = content[:match.start(1)] + value + content[match.end(1):]
    path.write_text(content, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("Version must use MAJOR.MINOR.PATCH")

    manifest_path = RELEASES / f"{args.version}.json"
    if not manifest_path.exists():
        if args.check:
            raise SystemExit(f"Missing immutable release manifest: {manifest_path}")
        RELEASES.mkdir(parents=True, exist_ok=True)
        values = {name: new_flag() for name in NAMES}
        while len(set(values.values())) != len(NAMES):
            values = {name: new_flag() for name in NAMES}
        manifest = {
            "lab": "strutted", "version": args.version,
            "format": "TTP{16-lowercase-base32}", "flags": values,
            "locations": LOCATIONS, "permissions": PERMISSIONS,
            "notes": (
                "The Web Flag is seeded into SQLite APP_CONFIG on first application "
                "initialization; the seed file is removed. User and Root Flags are "
                "static files. Runtime does not generate or rotate any Flag."
            )
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    values = manifest.get("flags", {})
    if manifest.get("lab") != "strutted" or manifest.get("version") != args.version:
        raise SystemExit("Strutted manifest lab/version mismatch")
    if set(values) != set(NAMES) or any(not isinstance(values.get(n), str) or not FLAG_RE.fullmatch(values[n]) for n in NAMES):
        raise SystemExit("Strutted Flag format mismatch")
    if len(set(values.values())) != len(NAMES) or manifest.get("locations") != LOCATIONS or manifest.get("permissions") != PERMISSIONS:
        raise SystemExit("Strutted manifest locations, permissions or distinct Flags mismatch")

    expected = {name: values[name] + "\n" for name in NAMES}
    if args.check:
        for name in NAMES:
            if (FLAGS / f"{name}.txt").read_text(encoding="utf-8") != expected[name]:
                raise SystemExit(f"Image seed mismatch: {name}")
        for slug, (path, names) in CHALLENGES.items():
            answers = challenge_answers(path, len(names))
            if answers != [values[name] for name in names]:
                raise SystemExit(f"Challenge answer mismatch: {slug}")
        print(f"Strutted {args.version}: manifest, image seeds and Quiz answers match")
        return

    FLAGS.mkdir(parents=True, exist_ok=True)
    for name in NAMES:
        (FLAGS / f"{name}.txt").write_text(expected[name], encoding="utf-8")
    for slug, (path, names) in CHALLENGES.items():
        sync_challenge(path, [values[name] for name in names])
    print(f"Strutted {args.version}: image seeds and Quiz answers synchronized")


if __name__ == "__main__":
    main()
