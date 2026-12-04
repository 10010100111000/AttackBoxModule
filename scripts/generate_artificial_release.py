#!/usr/bin/env python3
"""Generate one immutable Artificial release and synchronize all six Flags."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
import string
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/artificial"
FLAGS_DIR = LAB / "flags"
MANIFEST_DIR = FLAGS_DIR / "releases"
WEB_CHALLENGE = ROOT / "challenges/artificial-web/Artificial Web.md"
FULL_CHALLENGE = ROOT / "challenges/artificial/Artificial.md"
SUPERVISOR = LAB / "config/supervisord.conf"
ROOT_CONFIG = LAB / "config/root-scripts-config.json"

VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
SECRET_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}[A-Za-z0-9]{43}$")
NAMES = ("web", "database", "user", "backrest_jwt", "backrest_snapshot", "root")
SECRET_NAMES = ("flask_session_key", "backrest_jwt_secret")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def new_secret(flag: str) -> str:
    suffix = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(43))
    return flag + suffix


def answer_matches(content: str) -> list[re.Match[str]]:
    return list(re.finditer(r'(?m)^answer: "[^"]+"$', content))


def replace_answers(content: str, values: list[str], expected_count: int, path: Path) -> str:
    matches = answer_matches(content)
    if len(matches) != expected_count:
        raise SystemExit(f"{path.relative_to(ROOT)} must contain exactly {expected_count} Flag answers")
    for match, value in reversed(list(zip(matches, values))):
        content = content[:match.start()] + f'answer: "{value}"' + content[match.end():]
    return content


def replace_flask_secret(content: str, secret: str) -> str:
    lines = content.splitlines()
    found = False
    for index, line in enumerate(lines):
        if not line.startswith("environment="):
            continue
        if "FLASK_SECRET_KEY=" in line:
            lines[index] = re.sub(
                r'FLASK_SECRET_KEY="[^"]*"',
                f'FLASK_SECRET_KEY="{secret}"',
                line,
            )
        else:
            lines[index] = line + f',FLASK_SECRET_KEY="{secret}"'
        found = True
        break
    if not found:
        raise SystemExit(f"{SUPERVISOR.relative_to(ROOT)} has no Supervisor environment= line")
    return "\n".join(lines) + "\n"


def validate_manifest(manifest: dict, version: str) -> tuple[dict, dict]:
    if manifest.get("lab") != "artificial" or manifest.get("version") != version:
        raise SystemExit("existing Artificial release manifest has an invalid identity")
    flags = manifest.get("flags", {})
    secrets_map = manifest.get("secrets", {})
    if set(flags) != set(NAMES) or set(secrets_map) != set(SECRET_NAMES):
        raise SystemExit("existing Artificial release manifest has an invalid schema")
    if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in NAMES):
        raise SystemExit("existing Artificial release manifest contains an invalid Flag")
    if len(set(flags.values())) != len(NAMES):
        raise SystemExit("Artificial release Flags must be distinct")
    if any(not isinstance(secrets_map[name], str) or not SECRET_RE.fullmatch(secrets_map[name]) for name in SECRET_NAMES):
        raise SystemExit("existing Artificial release manifest contains an invalid application secret")
    if not secrets_map["flask_session_key"].startswith(flags["web"]):
        raise SystemExit("Flask session key must contain the Web Flag prefix")
    if not secrets_map["backrest_jwt_secret"].startswith(flags["backrest_jwt"]):
        raise SystemExit("Backrest JWT signing key must contain the Backrest Flag prefix")
    return flags, secrets_map


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version

    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be semantic version, e.g. 1.0.0")

    # Validate both Challenge shapes and the Supervisor template before writing.
    web_content = WEB_CHALLENGE.read_text(encoding="utf-8")
    full_content = FULL_CHALLENGE.read_text(encoding="utf-8")
    supervisor_content = SUPERVISOR.read_text(encoding="utf-8")
    if len(answer_matches(web_content)) != 2:
        raise SystemExit(f"{WEB_CHALLENGE.relative_to(ROOT)} must contain exactly 2 Flag answers")
    if len(answer_matches(full_content)) != 6:
        raise SystemExit(f"{FULL_CHALLENGE.relative_to(ROOT)} must contain exactly 6 Flag answers")
    if not any(line.startswith("environment=") for line in supervisor_content.splitlines()):
        raise SystemExit(f"{SUPERVISOR.relative_to(ROOT)} has no Supervisor environment= line")

    manifest_path = MANIFEST_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags, secret_values = validate_manifest(manifest, version)
        action = "reused"
    else:
        flags = {name: new_flag() for name in NAMES}
        secret_values = {
            "flask_session_key": new_secret(flags["web"]),
            "backrest_jwt_secret": new_secret(flags["backrest_jwt"]),
        }
        manifest = {
            "lab": "artificial",
            "version": version,
            "format": "TTP{16-lowercase-base32; 64 characters for 64-byte service signing keys}",
            "flags": flags,
            "secrets": secret_values,
            "locations": {
                "web": "FLASK_SECRET_KEY used by the real Flask session signer and supplied to the Gunicorn worker by Supervisor",
                "database": "username field of a valid model-review account in the existing SQLite user table; the account owns a real record in the existing model table",
                "user": "/home/gael/user.txt",
                "backrest_jwt": "the actual 64-byte Backrest JWT signing key at backrest/jwt-secret inside /var/backups/backrest_backup.tar.gz",
                "backrest_snapshot": "audit_reference in /root/scripts/config.json, retrieved through the real Backrest snapshot restore/download workflow",
                "root": "/root/root.txt"
            },
            "teaching_extensions": [
                "The Web Flag is the prefix of a 64-byte high-entropy Flask session signing key; the suffix preserves key strength.",
                "The Database Flag is a valid model-review username in the existing user table; that account owns a valid record in the existing model table. No new table or endpoint is added.",
                "The Backrest JWT Flag is the prefix of the actual 64-byte JWT signing key consumed by Backrest 1.7.2; the suffix preserves key strength.",
                "The snapshot Flag is an audit_reference value in the existing /root/scripts/config.json path; the player retrieves it through Backrest's real Plan, Backup, Snapshot, Restore and signed-download features.",
                "These teaching checkpoints are TryToPwn additions, not original HTB Flag values or claims about original file contents."
            ],
            "notes": [
                "The original HTB User and Root Flag paths remain unchanged.",
                "The same release version reuses its Manifest and secrets. Only a new version rotates them.",
                "No fake Flag API, new Flag database table, or independent restore-note file is introduced."
            ]
        }
        action = "generated"

    new_web = replace_answers(web_content, [flags["web"], flags["database"]], 2, WEB_CHALLENGE)
    new_full = replace_answers(full_content, [flags[name] for name in NAMES], 6, FULL_CHALLENGE)
    new_supervisor = replace_flask_secret(supervisor_content, secret_values["flask_session_key"])
    root_config = {
        "profile": "nightly-root-backup",
        "retention": {"daily": 7, "weekly": 4},
        "audit_reference": flags["backrest_snapshot"],
    }

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    if not manifest_path.exists():
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (FLAGS_DIR / "database.txt").write_text(flags["database"] + "\n", encoding="utf-8")
    (FLAGS_DIR / "user.txt").write_text(flags["user"] + "\n", encoding="utf-8")
    (FLAGS_DIR / "root.txt").write_text(flags["root"] + "\n", encoding="utf-8")
    (FLAGS_DIR / "backrest_jwt_secret.txt").write_text(secret_values["backrest_jwt_secret"], encoding="utf-8")
    SUPERVISOR.write_text(new_supervisor, encoding="utf-8")
    ROOT_CONFIG.write_text(json.dumps(root_config, indent=2) + "\n", encoding="utf-8")
    WEB_CHALLENGE.write_text(new_web, encoding="utf-8")
    FULL_CHALLENGE.write_text(new_full, encoding="utf-8")

    print(f"Artificial {version}: {action}; six Flags and their real application/configuration seeds synchronized")
    print("Flag and secret values are intentionally not printed.")


if __name__ == "__main__":
    main()
