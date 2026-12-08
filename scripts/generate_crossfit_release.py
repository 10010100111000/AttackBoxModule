#!/usr/bin/env python3
"""Generate or verify immutable CrossFit Flags and all progressive Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_DIR = ROOT / "labs/crossfit/flags"
RELEASE_DIR = FLAG_DIR / "releases"
CHALLENGES = {
    "web": (ROOT / "challenges/crossfit-web/IronPulse Web.md", ["web"]),
    "user": (ROOT / "challenges/crossfit-user/Shift Supervisor.md", ["web", "user"]),
    "root": (ROOT / "challenges/crossfit-root/Archive Duty.md", ["web", "user", "root"]),
}
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return "TTP{" + token + "}"


def validate_flags(flags: dict[str, str]) -> None:
    if set(flags) != {"web", "user", "root"}:
        raise SystemExit("CrossFit manifest must contain web, user and root Flags")
    if len(set(flags.values())) != 3:
        raise SystemExit("CrossFit Flags must be unique")
    if not all(FLAG_RE.fullmatch(value) for value in flags.values()):
        raise SystemExit("CrossFit manifest contains an invalid Flag")


def answer_values(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    return re.findall(r'(?m)^answer: "([^"]+)"$', text)


def write_answers(path: Path, values: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    pattern = r'(?m)^answer: "[^"]+"$'
    matches = list(re.finditer(pattern, text))
    if len(matches) != len(values):
        raise SystemExit(f"{path.relative_to(ROOT)}: expected {len(values)} answer slots, found {len(matches)}")
    iterator = iter(values)
    updated, count = re.subn(pattern, lambda _: 'answer: "' + next(iterator) + '"', text)
    if count != len(values):
        raise SystemExit(f"{path.relative_to(ROOT)}: could not synchronize all answer slots")
    path.write_text(updated, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be a three-part numeric version such as 1.0.0")

    manifest_path = RELEASE_DIR / (args.version + ".json")
    if not manifest_path.is_file():
        if args.check:
            raise SystemExit("CrossFit release manifest is missing")
        flags = {"web": new_flag(), "user": new_flag(), "root": new_flag()}
        while len(set(flags.values())) != 3:
            flags = {"web": new_flag(), "user": new_flag(), "root": new_flag()}
        manifest = {
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": flags,
        }
        RELEASE_DIR.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    else:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("version") != args.version:
            raise SystemExit("manifest version does not match the requested version")
        flags = manifest.get("flags", {})

    validate_flags(flags)
    expected_files = {
        "web": FLAG_DIR / "web.txt",
        "user": FLAG_DIR / "user.txt",
        "root": FLAG_DIR / "root.txt",
    }

    if args.check:
        for key, path in expected_files.items():
            if path.read_text(encoding="utf-8").strip() != flags[key]:
                raise SystemExit(f"{path.relative_to(ROOT)} does not match the release manifest")
        for name, (path, keys) in CHALLENGES.items():
            expected = [flags[key] for key in keys]
            if answer_values(path) != expected:
                raise SystemExit(f"{path.relative_to(ROOT)} does not match the release manifest")
        print("CrossFit release manifest, target seed files and progressive Challenge answers match.")
        return

    FLAG_DIR.mkdir(parents=True, exist_ok=True)
    for key, path in expected_files.items():
        path.write_text(flags[key] + "\n", encoding="utf-8")
    for name, (path, keys) in CHALLENGES.items():
        write_answers(path, [flags[key] for key in keys])
    print(f"CrossFit release {args.version} generated or reused; target seeds and Challenge answers synchronized.")


if __name__ == "__main__":
    main()
