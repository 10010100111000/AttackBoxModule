#!/usr/bin/env python3
"""Generate immutable Conversor release Flags and sync all active Challenge answers."""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import secrets

ROOT = pathlib.Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/conversor"
FLAGS = LAB / "flags"
MANIFESTS = FLAGS / "releases"
CHALLENGES = (
    (ROOT / "challenges/file-security/conversor/Conversor Web.md", ("web",)),
    (ROOT / "challenges/network-services/conversor/Conversor Access.md", ("user",)),
    (ROOT / "challenges/linux-privilege-escalation/conversor/Root Access.md", ("root",)),
)
NAMES = ("web", "user", "root")
FLAG_RE = re.compile(r"^TTP\{[a-f0-9]{16}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


def new_flag() -> str:
    return "TTP{" + secrets.token_hex(8) + "}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be semantic x.y.z")

    MANIFESTS.mkdir(parents=True, exist_ok=True)
    path = MANIFESTS / f"{args.version}.json"
    if path.exists():
        manifest = json.loads(path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("lab") != "conversor" or manifest.get("version") != args.version or set(flags) != set(NAMES):
            raise SystemExit("existing release manifest schema mismatch")
        if any(not isinstance(flags[n], str) or not FLAG_RE.fullmatch(flags[n]) for n in NAMES):
            raise SystemExit("existing release manifest contains invalid Flags")
        if len(set(flags.values())) != 3:
            raise SystemExit("release Flags must be unique")
        action = "reused"
    else:
        flags = {name: new_flag() for name in NAMES}
        manifest = {
            "lab": "conversor",
            "version": args.version,
            "format": "TTP{16-lowercase-hex}",
            "flags": flags,
            "locations": {
                "web": "/var/www/conversor.htb/web.txt",
                "user": "/home/labuser/user.txt",
                "root": "/root/root.txt",
            },
            "lab_only_credentials": {
                "ssh_username": "labuser",
                "ssh_password": "ConversorLab!2026",
                "note": "Intentionally created for this standalone reproduction; not represented as the original HTB credentials."
            },
        }
        path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        (FLAGS / f"{name}.txt").write_text(flags[name] + "\n", encoding="utf-8")

    for challenge, names in CHALLENGES:
        content = challenge.read_text(encoding="utf-8")
        matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
        if len(matches) != len(names):
            raise SystemExit(
                f"{challenge.relative_to(ROOT)} must have {len(names)} Flag answers, found {len(matches)}"
            )
        if not re.search(r"(?m)^lab: conversor$", content):
            raise SystemExit(f"{challenge.relative_to(ROOT)} is missing lab: conversor")
        for match, name in reversed(list(zip(matches, names))):
            content = content[:match.start(1)] + flags[name] + content[match.end(1):]
        challenge.write_text(content, encoding="utf-8")

    print(f"Conversor {args.version}: {action}; three target seeds and three active Challenge answers synchronized")


if __name__ == "__main__":
    main()
