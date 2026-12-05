#!/usr/bin/env python3
"""Validate immutable PermX release Flags, credential reuse and Challenge answers."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/permx"
FLAGS_DIR = LAB / "flags"
MANIFEST_DIR = FLAGS_DIR / "releases"
CREDENTIALS_DIR = LAB / "credentials" / "releases"
DEFAULT_FLAGS = {
    "user": "TTP{ch4m1l0_c0nf1g_g1v35_ssh}",
    "root": "TTP{4cl_5ymb0l1c_l1nk_r00t}",
}
FLAG_RE = re.compile(r"^TTP\\{[a-z0-9_]{8,48}\\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)$")
CHALLENGES = (
    (ROOT / "challenges/permx-web/PermX Web.md", ("user",)),
    (ROOT / "challenges/permx-root/PermX Root.md", ("user", "root")),
)


def sync_challenge(path: Path, names: tuple[str, ...], values: dict[str, str], check: bool) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: permx$", content):
        raise SystemExit(f"{path.relative_to(ROOT)} is missing lab: permx")
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != len(names):
        raise SystemExit(f"{path.relative_to(ROOT)}: expected {len(names)} Quiz answers, found {len(matches)}")
    updated = content
    for match, name in reversed(list(zip(matches, names))):
        expected = values[name]
        if check and match.group(1) != expected:
            raise SystemExit(f"{path.relative_to(ROOT)} has an out-of-sync {name} answer")
        updated = updated[:match.start(1)] + expected + updated[match.end(1):]
    if not check and updated != content:
        path.write_text(updated, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be semantic x.y.z")

    manifest_path = MANIFEST_DIR / f"{args.version}.json"
    credentials_path = CREDENTIALS_DIR / f"{args.version}.json"
    if not manifest_path.is_file() or not credentials_path.is_file():
        raise SystemExit("missing immutable PermX release manifest or credential seed")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    credentials = json.loads(credentials_path.read_text(encoding="utf-8"))
    values = manifest.get("flags", {})
    if manifest.get("lab") != "permx" or manifest.get("version") != args.version:
        raise SystemExit("PermX Flag manifest Lab/version mismatch")
    if credentials.get("lab") != "permx" or credentials.get("version") != args.version:
        raise SystemExit("PermX credential manifest Lab/version mismatch")
    if set(values) != set(DEFAULT_FLAGS):
        raise SystemExit("PermX release must contain exactly user and root Flags")
    if any(not isinstance(values[name], str) or not FLAG_RE.fullmatch(values[name]) for name in DEFAULT_FLAGS):
        raise SystemExit("PermX manifest contains an invalid TTP L33t Flag")
    if len(set(values.values())) != 2:
        raise SystemExit("PermX User and Root Flags must be distinct")
    if credentials["database"]["password"] != credentials["local_user"]["password"]:
        raise SystemExit("database and mtz credentials must remain identical for the intended reuse path")
    if credentials["local_user"]["name"] != "mtz" or credentials["database"]["user"] != "chamilo":
        raise SystemExit("unexpected PermX credential identity")

    for name, value in values.items():
        seed_path = FLAGS_DIR / f"{name}.txt"
        expected = value + "\\n"
        if args.check:
            if not seed_path.is_file() or seed_path.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"target seed is out of sync: {seed_path.relative_to(ROOT)}")
        else:
            seed_path.write_text(expected, encoding="utf-8")

    for path, names in CHALLENGES:
        if not path.is_file():
            raise SystemExit(f"missing Challenge document: {path.relative_to(ROOT)}")
        sync_challenge(path, names, values, args.check)

    print(f"PermX {args.version}: {'verified' if args.check else 'synchronized'} two immutable TTP L33t Flags and credential reuse.")
    print("Flag and credential values are intentionally not printed.")


if __name__ == "__main__":
    main()
