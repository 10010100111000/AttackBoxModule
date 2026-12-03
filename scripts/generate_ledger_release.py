#!/usr/bin/env python3
"""Generate or verify immutable Ledger Flag releases and Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/ledger"
FLAG_NAMES = ("invoice", "inventory", "office")
FLAG_PATTERN = re.compile(r"TTP\{[a-z2-7]{16}\}")
VERSION_PATTERN = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
CHALLENGES = (
    ROOT / "challenges/ledger-invoice-archive/Invoice-Archive.md",
    ROOT / "challenges/ledger-stock-transfer/Stock-Transfer.md",
    ROOT / "challenges/ledger-office-directory/Office-Directory.md",
)


def new_flag() -> str:
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower() + "}"


def expected_answers(flags: dict[str, str]) -> list[list[str]]:
    return [
        [flags["invoice"]],
        [flags["invoice"], flags["inventory"]],
        [flags["invoice"], flags["inventory"], flags["office"]],
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    if not VERSION_PATTERN.fullmatch(args.version):
        raise SystemExit("Use a semantic version such as 0.1.0")

    manifest_path = LAB / "flags" / "releases" / f"{args.version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    elif args.check:
        raise SystemExit(f"Missing immutable release manifest: {manifest_path}")
    else:
        manifest = {
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": {name: new_flag() for name in FLAG_NAMES},
        }
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    flags = manifest.get("flags", {})
    if manifest.get("version") != args.version or set(flags) != set(FLAG_NAMES):
        raise SystemExit("Ledger release manifest has an invalid version or Flag set")
    if len(set(flags.values())) != len(FLAG_NAMES):
        raise SystemExit("Ledger release Flags must be distinct")
    if any(not isinstance(value, str) or not FLAG_PATTERN.fullmatch(value) for value in flags.values()):
        raise SystemExit("Ledger release contains an invalid Flag")

    for name, value in flags.items():
        seed_path = LAB / "flags" / f"{name}.txt"
        if args.check:
            if not seed_path.is_file() or seed_path.read_text(encoding="utf-8").strip() != value:
                raise SystemExit(f"Image seed does not match release manifest: {seed_path}")
        else:
            seed_path.write_text(value + "\n", encoding="utf-8")

    for challenge_path, answers in zip(CHALLENGES, expected_answers(flags)):
        body = challenge_path.read_text(encoding="utf-8")
        found = re.findall(r'(?m)^answer: "([^"]+)"$', body)
        if args.check:
            if found != answers:
                raise SystemExit(f"Challenge answers do not match release manifest: {challenge_path}")
        else:
            if len(found) != len(answers):
                raise SystemExit(
                    f"{challenge_path}: expected {len(answers)} Quiz answers, found {len(found)}"
                )
            answer_iter = iter(answers)
            body = re.sub(
                r'(?m)^answer: "[^"]+"$',
                lambda _: 'answer: "' + next(answer_iter) + '"',
                body,
            )
            challenge_path.write_text(body, encoding="utf-8")

    action = "verified" if args.check else "generated/reused"
    print(f"Ledger release {args.version}: {action}; Manifest, image seeds and cumulative Challenge answers match")


if __name__ == "__main__":
    main()
