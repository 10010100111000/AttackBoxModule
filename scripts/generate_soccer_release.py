#!/usr/bin/env python3
"""Generate a versioned Soccer Web Flag and synchronize the real MariaDB seed and Challenge."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE_DIR = ROOT / "labs/soccer/flags/releases"
DATABASE_SEED = ROOT / "labs/soccer/db/init.sql"
CHALLENGE = ROOT / "challenges/integrated/soccer/Soccer.md"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 1.0.0")

    RELEASE_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASE_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flag = manifest.get("flag")
        if manifest.get("version") != version or not isinstance(flag, str) or not FLAG_RE.fullmatch(flag):
            raise SystemExit("existing Soccer release manifest is invalid")
        action = "reused"
    else:
        flag = new_flag()
        manifest = {"version": version, "format": "TTP{16-lowercase-base32}", "flag": flag}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    database = DATABASE_SEED.read_text(encoding="utf-8")
    updated_db, db_count = re.subn(
        r"(?m)^INSERT IGNORE INTO accounts \(id,username,password,email,goal\) VALUES \(1,'player','PlayerOftheMatch2022','player@player\.htb','[^']*'\);$",
        f"INSERT IGNORE INTO accounts (id,username,password,email,goal) VALUES (1,'player','PlayerOftheMatch2022','player@player.htb','{flag}');",
        database,
        count=1,
    )
    if db_count != 1:
        raise SystemExit("expected exactly one Soccer player account Flag seed")
    DATABASE_SEED.write_text(updated_db, encoding="utf-8")

    challenge = CHALLENGE.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: soccer$", challenge):
        raise SystemExit("Soccer Challenge is not mapped to the Soccer Lab")
    updated_challenge, challenge_count = re.subn(
        r'(?m)^answer: "TTP\{[a-z2-7]{16}\}"$',
        f'answer: "{flag}"',
        challenge,
        count=1,
    )
    if challenge_count != 1:
        raise SystemExit("expected exactly one Soccer Challenge Flag answer")
    CHALLENGE.write_text(updated_challenge, encoding="utf-8")

    print(f"Soccer release {version}: {action}; one random 80-bit Web Flag")
    print(f"Manifest: {manifest_path.relative_to(ROOT)}")
    print("MariaDB account seed and Challenge answer synchronized; Flag value not printed.")


if __name__ == "__main__":
    main()
