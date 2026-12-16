#!/usr/bin/env python3
"""Generate versioned Forge Flags and synchronize image seeds and Challenge answers."""
from __future__ import annotations
import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/forge"
MANIFESTS = LAB / "flags/releases"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
FLAG_NAMES = ("ssrf", "ftp", "user", "root")
CHALLENGES = {
    "integrated": (ROOT / "challenges/forge/Forge.md", ["ssrf", "ftp", "user", "root"]),
    "ssrf": (ROOT / "challenges/forge-internal-portal/Internal Portal.md", ["ssrf"]),
    "ftp": (ROOT / "challenges/forge-ftp-file-read/FTP File Read.md", ["ssrf", "ftp"]),
    "ssh": (ROOT / "challenges/forge-ssh-foothold/SSH Foothold.md", ["ssrf", "ftp", "user"]),
    "privesc": (ROOT / "challenges/forge-remote-manage/Remote Manage.md", ["ssrf", "ftp", "user", "root"]),
}

def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"

def sync_answers(path: Path, expected: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != len(expected) or "lab: forge" not in content:
        raise SystemExit(f"{path}: expected {len(expected)} answer(s) and lab: forge")
    for match, flag in reversed(list(zip(matches, expected))):
        content = content[:match.start(1)] + flag + content[match.end(1):]
    path.write_text(content, encoding="utf-8")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFESTS / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("version") != version or set(flags) != set(FLAG_NAMES):
            raise SystemExit("existing Forge release manifest is invalid")
        if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in FLAG_NAMES):
            raise SystemExit("existing Forge release contains an invalid Flag")
        if len(set(flags.values())) != len(FLAG_NAMES):
            raise SystemExit("all four Forge Flags must be distinct")
        action = "reused"
    else:
        flags = {name: new_flag() for name in FLAG_NAMES}
        while len(set(flags.values())) != len(FLAG_NAMES):
            flags = {name: new_flag() for name in FLAG_NAMES}
        manifest = {
            "version": version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
            "stages": ["internal_ssrf", "ftp_file_read", "ssh_foothold", "root_privesc"],
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"
    for name in FLAG_NAMES:
        (LAB / "flags" / f"{name}.txt").write_text(flags[name] + "\n", encoding="utf-8")
    for _name, (path, names) in CHALLENGES.items():
        sync_answers(path, [flags[name] for name in names])
    print(f"Forge release {version}: {action}; four distinct baked Flags synchronized with five Challenges")

if __name__ == "__main__":
    main()
