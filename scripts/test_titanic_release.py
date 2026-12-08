#!/usr/bin/env python3
"""Validate Titanic 0.2.0 immutable Flags, archive data and Challenge bindings."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/titanic"
VERSION = "0.2.0"
NAMES = ("archive", "gitea", "user", "root")
CHALLENGES = {
    "titanic-booking": ("challenges/titanic-booking/PassengerManifest.md", ("archive",)),
    "titanic-engineering": ("challenges/titanic-engineering/PrivateLedger.md", ("archive", "gitea")),
    "titanic-web": ("challenges/titanic-web/DeveloperAccount.md", ("archive", "gitea", "user")),
    "titanic-linux": ("challenges/titanic-linux/LastDeparture.md", ("archive", "gitea", "user", "root")),
}
MAPPING = {
    "titanic-booking": ["booking-archive-flag"],
    "titanic-engineering": ["booking-archive-flag", "gitea-private-flag"],
    "titanic-web": ["booking-archive-flag", "gitea-private-flag", "user-flag"],
    "titanic-linux": ["booking-archive-flag", "gitea-private-flag", "user-flag", "root-flag"],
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
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")


def fail(message):
    raise SystemExit("Titanic release validation failed: " + message)


def main():
    path = LAB / "flags/releases" / (VERSION + ".json")
    if not path.is_file():
        fail("missing versioned release manifest")
    manifest = json.loads(path.read_text(encoding="utf-8"))
    flags = manifest.get("flags", {})
    if manifest.get("lab") != "titanic" or manifest.get("version") != VERSION:
        fail("manifest Lab/version mismatch")
    if set(flags) != set(NAMES) or any(not isinstance(flags[n], str) or not FLAG_RE.fullmatch(flags[n]) for n in NAMES):
        fail("manifest Flag set or format invalid")
    if len(set(flags.values())) != len(NAMES):
        fail("release Flags must be distinct")
    if manifest.get("locations") != LOCATIONS or manifest.get("permissions") != PERMISSIONS:
        fail("manifest locations or permissions differ from the current contract")

    baseline = json.loads((LAB / "flags/releases/0.1.0.json").read_text(encoding="utf-8"))
    if flags["user"] != baseline["flags"]["user"] or flags["root"] != baseline["flags"]["root"]:
        fail("expanded release must preserve the original User and Root Flag values")

    for name in NAMES:
        flag_file = LAB / "flags" / (name + ".txt")
        if not flag_file.is_file() or flag_file.read_text(encoding="utf-8").strip() != flags[name]:
            fail("baked " + name + " Flag differs from manifest")

    archive = json.loads((LAB / "private/booking-archive.json").read_text(encoding="utf-8"))
    refs = [item.get("reconciliation_reference") for item in archive.get("bookings", [])]
    if flags["archive"] not in refs:
        fail("booking archive does not contain the Archive Flag as a reconciliation reference")

    for slug, (relative, names) in CHALLENGES.items():
        challenge = ROOT / relative
        if not challenge.is_file():
            fail("missing Challenge " + slug)
        content = challenge.read_text(encoding="utf-8")
        if not re.search(r"(?m)^lab: titanic$", content):
            fail(slug + " is not bound to Titanic")
        if re.search(r"(?m)^hint:", content):
            fail(slug + " must not define a hint")
        answers = re.findall(r'(?m)^answer: "([^"]+)"$', content)
        if answers != [flags[name] for name in names]:
            fail(slug + " answer list differs from manifest")

    mapping = json.loads((LAB / "writeup-challenges.json").read_text(encoding="utf-8"))
    if mapping.get("schema_version") != 1 or mapping.get("challenges") != MAPPING:
        fail("writeup mapping differs from Challenge stages")

    print("PASS: Titanic 0.2.0 four-Flag manifest, protected archive data and Challenge answers are consistent.")
    print("PASS: 0.1.0 User and Root Flag values are unchanged.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
