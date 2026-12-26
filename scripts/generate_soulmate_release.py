#!/usr/bin/env python3
"""Generate immutable Soulmate Flags and synchronize all Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import pathlib
import re
import secrets

ROOT = pathlib.Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/soulmate"
FLAGS = LAB / "flags"
MANIFESTS = FLAGS / "releases"
START_SCRIPT = LAB / "erlang/start.escript"
NAMES = ("admin", "web", "credential", "user", "root")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
CREDENTIAL_MARKER_RE = re.compile(r"(?m)^%% TTP_CREDENTIAL_FLAG: (TTP\{[a-z2-7]{16}\})$")
CHALLENGES = (
    (ROOT / "challenges/soulmate-crushftp-admin-access/File Portal Admin.md", ("admin",)),
    (ROOT / "challenges/soulmate-php-webshell-upload/File Upload.md", ("admin", "web")),
    (ROOT / "challenges/soulmate-erlang-credentials/Service Credentials.md", ("admin", "web", "credential")),
    (ROOT / "challenges/soulmate-ssh-foothold/Host Account Access.md", ("admin", "web", "credential", "user")),
    (ROOT / "challenges/soulmate-erlang-ssh/System Service Access.md", NAMES),
    (ROOT / "challenges/soulmate-full-chain/Soulmate Full Chain.md", NAMES),
)


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def sync_answers(path: pathlib.Path, expected: tuple[str, ...], flags: dict[str, str]) -> None:
    content = path.read_text(encoding="utf-8")
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != len(expected):
        raise SystemExit(f"{path.relative_to(ROOT)}: expected {len(expected)} answer(s), found {len(matches)}")
    if not re.search(r"(?m)^lab: soulmate$", content):
        raise SystemExit(f"{path.relative_to(ROOT)} is missing lab: soulmate")
    for match, name in reversed(list(zip(matches, expected))):
        content = content[:match.start(1)] + flags[name] + content[match.end(1):]
    path.write_text(content, encoding="utf-8")


def sync_credential_marker(flag: str) -> None:
    content = START_SCRIPT.read_text(encoding="utf-8")
    matches = list(CREDENTIAL_MARKER_RE.finditer(content))
    if len(matches) != 1:
        raise SystemExit(f"{START_SCRIPT.relative_to(ROOT)} must contain exactly one TTP_CREDENTIAL_FLAG marker")
    match = matches[0]
    content = content[:match.start(1)] + flag + content[match.end(1):]
    START_SCRIPT.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be semantic x.y.z")

    MANIFESTS.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFESTS / f"{args.version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("lab") != "soulmate" or manifest.get("version") != args.version or set(flags) != set(NAMES):
            raise SystemExit("existing Soulmate release manifest schema mismatch")
        if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in NAMES):
            raise SystemExit("existing release manifest contains an invalid Flag")
        if len(set(flags.values())) != len(NAMES):
            raise SystemExit("all five Soulmate Flags must be distinct")
        action = "reused"
    else:
        flags = {name: new_flag() for name in NAMES}
        while len(set(flags.values())) != len(NAMES):
            flags = {name: new_flag() for name in NAMES}
        manifest = {
            "lab": "soulmate",
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
            "locations": {
                "admin": "/opt/crushftp/flags/admin.txt",
                "web": "sqlite:/var/www/soulmate.ttp/data/soulmate.db#app_settings.web_flag",
                "credential": "/usr/local/lib/erlang_login/start.escript#TTP_CREDENTIAL_FLAG",
                "user": "/home/ben/user.txt",
                "root": "/root/root.txt",
            },
            "stages": [
                "crushftp_admin_access",
                "php_webshell_execution",
                "erlang_credential_discovery",
                "openssh_user_access",
                "erlang_root_shell",
            ],
        }
        action = "generated"

    manifest["locations"] = {
        "admin": "/opt/crushftp/flags/admin.txt",
        "web": "sqlite:/var/www/soulmate.ttp/data/soulmate.db#app_settings.web_flag",
        "credential": "/usr/local/lib/erlang_login/start.escript#TTP_CREDENTIAL_FLAG",
        "user": "/home/ben/user.txt",
        "root": "/root/root.txt",
    }
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    for name in ("admin", "user", "root"):
        (FLAGS / f"{name}.txt").write_text(flags[name] + "\n", encoding="utf-8")
    for obsolete in ("web", "credential"):
        stale_seed = FLAGS / f"{obsolete}.txt"
        if stale_seed.exists():
            stale_seed.unlink()
    sync_credential_marker(flags["credential"])
    for path, names in CHALLENGES:
        sync_answers(path, names, flags)

    print(f"Soulmate {args.version}: {action}; five immutable Flags synchronized with six Challenges")


if __name__ == "__main__":
    main()
