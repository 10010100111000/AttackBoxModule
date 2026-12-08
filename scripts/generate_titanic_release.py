#!/usr/bin/env python3
"""Generate or reuse immutable Titanic Flags and synchronize Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/titanic"
FLAGS = LAB / "flags"
RELEASES = FLAGS / "releases"
NAMES = ("archive", "gitea", "user", "root")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
CHALLENGES = {
    "titanic-booking": (ROOT / "challenges/titanic-booking/PassengerManifest.md", ("archive",)),
    "titanic-engineering": (ROOT / "challenges/titanic-engineering/PrivateLedger.md", ("archive", "gitea")),
    "titanic-web": (ROOT / "challenges/titanic-web/DeveloperAccount.md", ("archive", "gitea", "user")),
    "titanic-linux": (ROOT / "challenges/titanic-linux/LastDeparture.md", ("archive", "gitea", "user", "root")),
}
LOCATIONS = {
    "archive": "/var/backups/titanic/booking-archive.json: bookings[].reconciliation_reference",
    "gitea": "private Gitea repository developer/ops-runbook:runbooks/incident-response.md",
    "user": "/home/developer/user.txt",
    "root": "/root/root.txt",
}
PERMISSIONS = {
    "archive": "root:www-data 0440; parent directory root:www-data 0750",
    "gitea": "private Gitea repository; repository storage parent developer:developer 0750",
    "user": "developer:developer 0400",
    "root": "root:root 0400",
}


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return "TTP{" + token + "}"


def validate(flags: dict[str, str]) -> None:
    if set(flags) != set(NAMES):
        raise SystemExit("Titanic release must contain archive, gitea, user and root Flags")
    if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in NAMES):
        raise SystemExit("Titanic release contains an invalid Flag")
    if len(set(flags.values())) != len(NAMES):
        raise SystemExit("Titanic release Flags must be distinct")


def write_archive(flag: str) -> None:
    archive = {
        "export": {
            "service": "Titanic Ocean Lines",
            "type": "booking-reconciliation",
            "period": "2026-Q4",
            "classification": "INTERNAL",
            "retention_days": 30,
        },
        "bookings": [
            {
                "booking_reference": "TOL-26041",
                "passenger": "Avery Cole",
                "route": "Southampton-Lisbon",
                "status": "refund-review",
                "reconciliation_reference": flag,
            },
            {
                "booking_reference": "TOL-26042",
                "passenger": "Morgan Reed",
                "route": "Southampton-Porto",
                "status": "settled",
                "reconciliation_reference": "TOL-RECON-26042",
            },
        ],
    }
    target = LAB / "private/booking-archive.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(archive, indent=2) + "\n", encoding="utf-8")


def sync_answers(path: Path, names: tuple[str, ...], flags: dict[str, str]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: titanic$", content):
        raise SystemExit("Challenge is not bound to lab: titanic: " + str(path.relative_to(ROOT)))
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != len(names):
        raise SystemExit("Unexpected Flag answer count in " + str(path.relative_to(ROOT)))
    for match, name in reversed(list(zip(matches, names))):
        content = content[:match.start(1)] + flags[name] + content[match.end(1):]
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must use numeric semver, e.g. 0.2.0")

    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / (args.version + ".json")
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("lab") != "titanic" or manifest.get("version") != args.version:
            raise SystemExit("Existing Titanic manifest has a Lab/version mismatch")
        validate(flags)
        if manifest.get("locations") != LOCATIONS or manifest.get("permissions") != PERMISSIONS:
            raise SystemExit("Existing Titanic manifest locations/permissions differ from the current contract")
        action = "reused"
    else:
        previous_path = RELEASES / "0.1.0.json"
        if not previous_path.is_file():
            raise SystemExit("Cannot create expanded release without the immutable 0.1.0 baseline")
        previous = json.loads(previous_path.read_text(encoding="utf-8"))
        previous_flags = previous.get("flags", {})
        if not all(name in previous_flags and FLAG_RE.fullmatch(previous_flags[name]) for name in ("user", "root")):
            raise SystemExit("The 0.1.0 baseline does not contain valid User and Root Flags")
        flags = {
            "archive": new_flag(),
            "gitea": new_flag(),
            "user": previous_flags["user"],
            "root": previous_flags["root"],
        }
        while len(set(flags.values())) != len(NAMES):
            flags["archive"] = new_flag()
            flags["gitea"] = new_flag()
        manifest = {
            "lab": "titanic",
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
            "locations": LOCATIONS,
            "permissions": PERMISSIONS,
            "notes": [
                "The archive and private-repository Flags are TTP training extensions, not claims about the original HTB machine.",
                "The original 0.1.0 User and Root Flag values are preserved unchanged.",
                "Archive is retrieved through the real booking download path traversal.",
                "Gitea is retrieved from a real private repository after recovering and authenticating with the developer credential.",
                "User is retrieved through SSH; Root is retrieved through the actual ImageMagick AppImage root-stage path."
            ],
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    validate(flags)
    for name in NAMES:
        (FLAGS / (name + ".txt")).write_text(flags[name] + "\n", encoding="utf-8")
    write_archive(flags["archive"])
    for path, names in CHALLENGES.values():
        sync_answers(path, names, flags)

    print("Titanic release " + args.version + ": " + action + "; four immutable Flags synchronized.")
    print("Original User and Root Flag values are preserved; Flag values are not printed.")


if __name__ == "__main__":
    main()
