#!/usr/bin/env python3
"""Generate or verify immutable Cronos Flags and cumulative Challenge answers."""
from __future__ import annotations

import argparse
import base64
import json
import pathlib
import re
import secrets

ROOT = pathlib.Path(__file__).resolve().parents[1]
FLAG_DIR = ROOT / "labs/cronos/flags"
RELEASES = FLAG_DIR / "releases"
NAMES = ("dns", "sql", "user", "root")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
CHALLENGES = (
    (ROOT / "challenges/cronos-dns-discovery/dns-discovery.md", ("dns",)),
    (ROOT / "challenges/cronos-admin-access/admin-access.md", ("dns", "sql")),
    (ROOT / "challenges/cronos-net-tool/net-tool.md", ("dns", "sql", "user")),
    (ROOT / "challenges/cronos-cron-audit/cron-audit.md", ("dns", "sql", "user", "root")),
    (ROOT / "challenges/cronos/Cronos.md", NAMES),
)


def fresh() -> str:
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower() + "}"


def flag_spans(content: str, path: pathlib.Path):
    blocks = list(re.finditer(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$", content))
    if not blocks:
        raise SystemExit(f"{path.relative_to(ROOT)} has no Quiz blocks")
    spans = []
    for index, block in enumerate(blocks, start=1):
        body = block.group(1)
        kinds = list(re.finditer(r"(?m)^kind: (question|flag)$", body))
        answers = list(re.finditer(r'(?m)^answer: "([^"]+)"$', body))
        if len(kinds) != 1 or len(answers) != 1 or not re.search(r"(?m)^hint: \|$", body):
            raise SystemExit(f"{path.relative_to(ROOT)} Quiz {index} must have one kind, answer and Hint")
        if kinds[0].group(1) == "flag":
            answer = answers[0]
            spans.append((block.start(1) + answer.start(1), block.start(1) + answer.end(1), answer.group(1)))
    return spans


def sync_challenge(path: pathlib.Path, sequence: tuple[str, ...], flags: dict[str, str], check: bool) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: cronos$", content):
        raise SystemExit(f"{path.relative_to(ROOT)} is missing lab: cronos")
    spans = flag_spans(content, path)
    if len(spans) != len(sequence):
        raise SystemExit(f"{path.relative_to(ROOT)} expected {len(sequence)} Flag Quiz answers, found {len(spans)}")
    updated = content
    for (start, end, actual), name in reversed(list(zip(spans, sequence))):
        expected = flags[name]
        if check and actual != expected:
            raise SystemExit(f"{path.relative_to(ROOT)} {name} Flag is out of sync")
        updated = updated[:start] + expected + updated[end:]
    if not check and updated != content:
        path.write_text(updated, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("Version must be numeric x.y.z")

    if not args.check:
        RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / (args.version + ".json")
    if manifest_path.exists():
        obj = json.loads(manifest_path.read_text(encoding="utf-8"))
        if obj.get("version") != args.version or not isinstance(obj.get("flags"), dict):
            raise SystemExit("Invalid immutable manifest")
        flags = obj["flags"]
        if set(flags) != set(NAMES) or len(set(flags.values())) != 4 or any(
            not isinstance(value, str) or not FLAG_RE.fullmatch(value) for value in flags.values()
        ):
            raise SystemExit("Expected four unique base32 Flags")
        action = "reused"
    elif args.check:
        raise SystemExit("Missing immutable Cronos release manifest: " + str(manifest_path))
    else:
        flags = {name: fresh() for name in NAMES}
        while len(set(flags.values())) != len(NAMES):
            flags = {name: fresh() for name in NAMES}
        obj = {"lab": "cronos", "version": args.version, "format": "TTP{16-lowercase-base32}", "flags": flags}
        manifest_path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name in NAMES:
        seed = FLAG_DIR / (name + ".txt")
        expected = flags[name] + "\n"
        if args.check:
            if not seed.is_file() or seed.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"Cronos {name} seed is out of sync")
        else:
            seed.write_text(expected, encoding="utf-8")

    for path, sequence in CHALLENGES:
        if not path.is_file():
            raise SystemExit("Missing Challenge: " + str(path.relative_to(ROOT)))
        sync_challenge(path, sequence, flags, args.check)

    print(f"Cronos {args.version}: {'verified' if args.check else action}; cumulative DNS, Web, User and Root Flag sequences synchronized")


if __name__ == "__main__":
    main()
