#!/usr/bin/env python3
"""Generate or verify immutable Conversor Flags and cumulative Challenge answers."""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import secrets

ROOT = pathlib.Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/conversor"
FLAGS = LAB / "flags"
MANIFESTS = FLAGS / "releases"
CHALLENGES = (
    (ROOT / "challenges/conversor/Conversor Web.md", ("web",)),
    (ROOT / "challenges/conversor-access/Conversor Access.md", ("web", "user")),
    (ROOT / "challenges/conversor-root-access/Root Access.md", ("web", "user", "root")),
)
NAMES = ("web", "user", "root")
FLAG_RE = re.compile(r"^TTP\{[a-f0-9]{16}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


def new_flag() -> str:
    return "TTP{" + secrets.token_hex(8) + "}"


def flag_answer_spans(content: str, path: pathlib.Path) -> list[tuple[int, int, str]]:
    blocks = list(re.finditer(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$", content))
    if not blocks:
        raise SystemExit(f"{path.relative_to(ROOT)} contains no Quiz blocks")
    flags: list[tuple[int, int, str]] = []
    for index, block in enumerate(blocks, start=1):
        body = block.group(1)
        kinds = list(re.finditer(r"(?m)^kind: (question|flag)$", body))
        answers = list(re.finditer(r'(?m)^answer: "([^"]+)"$', body))
        hints = list(re.finditer(r"(?m)^hint: \|$", body))
        if len(kinds) != 1 or len(answers) != 1 or len(hints) != 1:
            raise SystemExit(
                f"{path.relative_to(ROOT)} Quiz {index} must have exactly one kind, answer and Hint"
            )
        if kinds[0].group(1) == "flag":
            answer = answers[0]
            flags.append((block.start(1) + answer.start(1), block.start(1) + answer.end(1), answer.group(1)))
    return flags


def sync_challenge(path: pathlib.Path, names: tuple[str, ...], values: dict[str, str], check: bool) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: conversor$", content):
        raise SystemExit(f"{path.relative_to(ROOT)} is missing lab: conversor")
    matches = flag_answer_spans(content, path)
    if len(matches) != len(names):
        raise SystemExit(
            f"{path.relative_to(ROOT)}: expected {len(names)} Flag Quiz answers, found {len(matches)}"
        )
    updated = content
    for (start, end, actual), name in reversed(list(zip(matches, names))):
        expected = values[name]
        if check and actual != expected:
            raise SystemExit(f"{path.relative_to(ROOT)} has an out-of-sync {name} Flag answer")
        updated = updated[:start] + expected + updated[end:]
    if not check and updated != content:
        path.write_text(updated, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be semantic x.y.z")

    if not args.check:
        MANIFESTS.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFESTS / f"{args.version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("lab") != "conversor" or manifest.get("version") != args.version or set(flags) != set(NAMES):
            raise SystemExit("existing release manifest schema mismatch")
        if any(not isinstance(flags[n], str) or not FLAG_RE.fullmatch(flags[n]) for n in NAMES):
            raise SystemExit("existing release manifest contains invalid Flags")
        if len(set(flags.values())) != 3:
            raise SystemExit("release Flags must be unique")
        action = "reused"
    elif args.check:
        raise SystemExit(f"missing immutable Conversor release manifest: {manifest_path}")
    else:
        flags = {name: new_flag() for name in NAMES}
        manifest = {
            "lab": "conversor",
            "version": args.version,
            "format": "TTP{16-lowercase-hex}",
            "flags": flags,
            "locations": {
                "web": "/var/www/conversor.htb/web.txt",
                "user": "/home/labuser/user.txt",
                "root": "/root/root.txt",
            },
            "lab_only_credentials": {
                "ssh_username": "labuser",
                "ssh_password": "ConversorLab!2026",
                "note": "Intentionally created for this standalone reproduction; not represented as the original HTB credentials."
            },
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        seed = FLAGS / f"{name}.txt"
        expected = flags[name] + "\n"
        if args.check:
            if not seed.is_file() or seed.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"Conversor {name} Flag seed is out of sync")
        else:
            seed.write_text(expected, encoding="utf-8")

    for challenge, names in CHALLENGES:
        if not challenge.is_file():
            raise SystemExit(f"missing Challenge document: {challenge.relative_to(ROOT)}")
        sync_challenge(challenge, names, flags, args.check)

    print(f"Conversor {args.version}: {'verified' if args.check else action}; cumulative Web, User and Root Quiz answers synchronized")


if __name__ == "__main__":
    main()
