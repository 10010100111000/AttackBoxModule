#!/usr/bin/env python3
"""Generate a versioned Union qualifier/User/Root Flag set and sync Challenges."""
from __future__ import annotations
import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_DIR = ROOT / "labs/union/flags"
MANIFEST_DIR = FLAG_DIR / "releases"
CHALLENGES = {
    "qualifier": (ROOT / "challenges/12-union-qualifier/uhc-qualifier.md", ("qualifier",)),
    "user": (ROOT / "challenges/union-ssh-credential-reuse/ssh-credential-reuse.md", ("qualifier", "user")),
    "root": (ROOT / "challenges/union/http-header-firewall.md", ("qualifier", "user", "root")),
}
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
QUALIFIER_RE = re.compile(r"^UHC\{[a-f0-9]{32}\}$")
TTP_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")


def ttp_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def validate_flags(flags: dict[str, str]) -> None:
    if set(flags) != {"qualifier", "user", "root"}:
        raise SystemExit("Union release must contain qualifier, user and root Flags")
    if not QUALIFIER_RE.fullmatch(str(flags["qualifier"])):
        raise SystemExit("Union qualifier must use UHC{32-lowercase-hex}")
    if not TTP_RE.fullmatch(str(flags["user"])) or not TTP_RE.fullmatch(str(flags["root"])):
        raise SystemExit("Union User/Root Flags must use TTP{16-lowercase-base32}")
    if len(set(flags.values())) != 3:
        raise SystemExit("Union release Flags must be distinct")


def sync_answers(path: Path, answers: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: union$", content):
        raise SystemExit(f"{path.relative_to(ROOT)} is not mapped to the Union Lab")
    answer_re = re.compile(r'(?m)^answer: "([^"]+)"$')
    matches = list(answer_re.finditer(content))
    if len(matches) != len(answers):
        raise SystemExit(f"{path.relative_to(ROOT)}: expected {len(answers)} Flag answers, found {len(matches)}")
    for match, answer in reversed(list(zip(matches, answers))):
        content = content[:match.start(1)] + answer + content[match.end(1):]
    path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("version") != version:
            raise SystemExit("Union release manifest version mismatch")
        flags = manifest.get("flags")
        if not isinstance(flags, dict):
            raise SystemExit("Union release manifest is missing its flags object")
        validate_flags(flags)
        action = "reused"
    else:
        flags = {
            "qualifier": f"UHC{{{secrets.token_hex(16)}}}",
            "user": ttp_flag(),
            "root": ttp_flag(),
        }
        validate_flags(flags)
        manifest = {
            "version": version,
            "formats": {
                "qualifier": "UHC{32-lowercase-hex}",
                "user_root": "TTP{16-lowercase-base32}",
            },
            "flags": flags,
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    FLAG_DIR.mkdir(parents=True, exist_ok=True)
    for name, value in flags.items():
        (FLAG_DIR / f"{name}.txt").write_text(value + "\n", encoding="utf-8")
    for stage, (challenge_path, flag_names) in CHALLENGES.items():
        sync_answers(challenge_path, [flags[name] for name in flag_names])

    print(f"Union release {version}: {action}; three image seeds and three Challenge answers synchronized")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
