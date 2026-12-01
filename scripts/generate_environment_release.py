#!/usr/bin/env python3
"""Generate one immutable Environment release and synchronize all three Flags."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/environment"
FLAGS = LAB / "flags"
MANIFESTS = FLAGS / "releases"
WEB_CHALLENGE = ROOT / "challenges/environment-web/Environment Web.md"
FULL_CHALLENGE = ROOT / "challenges/environment/Environment.md"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
NAMES = ("web", "user", "root")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def read_challenge(path: Path, expected_count: int) -> str:
    content = path.read_text(encoding="utf-8")
    answers = list(re.finditer(r'(?m)^answer: "[^"]+"$', content))
    if len(answers) != expected_count:
        raise SystemExit(f"{path.relative_to(ROOT)} must contain exactly {expected_count} Flag answers")
    if not re.search(r"(?m)^lab: environment$", content):
        raise SystemExit(f"{path.relative_to(ROOT)} is missing lab: environment")
    return content


def replace_answers(content: str, values: list[str]) -> str:
    matches = list(re.finditer(r'(?m)^answer: "[^"]+"$', content))
    if len(matches) != len(values):
        raise SystemExit("Challenge answer count does not match the release schema")
    for match, value in reversed(list(zip(matches, values))):
        content = content[:match.start()] + f'answer: "{value}"' + content[match.end():]
    return content


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    version = args.version

    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be semantic version, e.g. 1.0.0")

    MANIFESTS.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFESTS / f"{version}.json"

    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        values = manifest.get("flags", {})
        if manifest.get("version") != version or set(values) != set(NAMES):
            raise SystemExit("existing Environment release manifest has an invalid schema")
        if any(not isinstance(values[name], str) or not FLAG_RE.fullmatch(values[name]) for name in NAMES):
            raise SystemExit("existing Environment release manifest contains an invalid Flag")
        if len(set(values.values())) != 3:
            raise SystemExit("Environment release Flags must be distinct")
        action = "reused"
    else:
        values = {name: new_flag() for name in NAMES}
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": values,
            "locations": {
                "web": "/var/lib/environment/web.txt",
                "user": "/home/hish/user.txt",
                "root": "/root/root.txt",
            },
            "permissions": {
                "web": "root:www-data 0640",
                "user": "hish:hish 0600",
                "root": "root:root 0600",
            },
            "user_flag_permission_deviation": (
                "The reference machine reports /home/hish/user.txt as root:hish 0644. "
                "This reproduction deliberately uses hish:hish 0600 so User Flag is obtained after SSH login."
            ),
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        (FLAGS / f"{name}.txt").write_text(values[name] + "\n", encoding="utf-8")

    web = read_challenge(WEB_CHALLENGE, 1)
    full = read_challenge(FULL_CHALLENGE, 3)
    WEB_CHALLENGE.write_text(replace_answers(web, [values["web"]]), encoding="utf-8")
    FULL_CHALLENGE.write_text(
        replace_answers(full, [values["web"], values["user"], values["root"]]),
        encoding="utf-8",
    )

    print(f"Environment {version}: {action}; Web/User/Root seeds and both Challenge answer sets synchronized")


if __name__ == "__main__":
    main()
