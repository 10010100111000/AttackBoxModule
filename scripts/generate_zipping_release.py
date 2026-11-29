#!/usr/bin/env python3
"""Generate three versioned Zipping Challenge Flags and sync real target data."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE_DIR = ROOT / "labs/zipping/flags/releases"
ARCHIVE_CONFIG = ROOT / "labs/zipping/site/shop/config.php"
DATABASE_SEED = ROOT / "labs/zipping/db/init.sql"
EXECUTION_SEED = ROOT / "labs/zipping/flags/user.txt"
CHALLENGES = {
    "flag01": ROOT / "challenges/file-security/zipping-archive-exposure/Archive Exposure.md",
    "flag02": ROOT / "challenges/sql-injection/zipping-broken-query/Broken Query.md",
    "flag03": ROOT / "challenges/integrated/zipping-file-to-execution/File to Execution.md",
}
FLAG_NAMES = ("flag01", "flag02", "flag03")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\\{[a-z2-7]{16}\\}$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def replace_once(path: Path, pattern: str, replacement: str, label: str) -> None:
    content = path.read_text(encoding="utf-8")
    updated, count = re.subn(pattern, replacement, content, count=1)
    if count != 1:
        raise SystemExit(f"expected exactly one {label} placeholder in {path}")
    path.write_text(updated, encoding="utf-8")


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
        flags = manifest.get("flags", {})
        if manifest.get("version") != version or set(flags) != set(FLAG_NAMES):
            raise SystemExit("existing Zipping release manifest is invalid or uses the legacy single-Flag schema")
        if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in FLAG_NAMES):
            raise SystemExit("existing Zipping release contains an invalid Flag")
        if len(set(flags.values())) != 3:
            raise SystemExit("Zipping Challenge Flags must be distinct")
        action = "reused"
    else:
        flags = {name: new_flag() for name in FLAG_NAMES}
        while len(set(flags.values())) != 3:
            flags = {name: new_flag() for name in FLAG_NAMES}
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\\n", encoding="utf-8")
        action = "generated"

    php = ARCHIVE_CONFIG.read_text(encoding="utf-8")
    php_updated, php_count = re.subn(
        r"(?m)^define\\('ARCHIVE_DISCLOSURE_FLAG', '[^']*'\\);$",
        f"define('ARCHIVE_DISCLOSURE_FLAG', '{flags['flag01']}');",
        php,
        count=1,
    )
    if php_count != 1:
        raise SystemExit("expected exactly one ARCHIVE_DISCLOSURE_FLAG definition")
    ARCHIVE_CONFIG.write_text(php_updated, encoding="utf-8")

    replace_once(
        DATABASE_SEED,
        r"(?m)^INSERT IGNORE INTO internal_notes \\(id, note\\) VALUES \\(1, '[^']*'\\);$",
        f"INSERT IGNORE INTO internal_notes (id, note) VALUES (1, '{flags['flag02']}');",
        "internal database Flag",
    )
    EXECUTION_SEED.write_text(flags["flag03"] + "\\n", encoding="utf-8")

    for name, path in CHALLENGES.items():
        content = path.read_text(encoding="utf-8")
        if not re.search(r"(?m)^lab: zipping$", content):
            raise SystemExit(f"{path} is not mapped to the Zipping Lab")
        updated, count = re.subn(
            r'(?m)^answer: "TTP\\{[a-z2-7]{16}\\}"$',
            f'answer: "{flags[name]}"',
            content,
            count=1,
        )
        if count != 1:
            raise SystemExit(f"expected exactly one {name} answer in {path}")
        path.write_text(updated, encoding="utf-8")

    print(f"Zipping release {version}: {action}; three distinct random 80-bit Web Flags")
    print(f"Manifest: {manifest_path.relative_to(ROOT)}")
    print("Config source, MariaDB seed, execution-stage file and three Challenge answers synchronized; values not printed.")


if __name__ == "__main__":
    main()
