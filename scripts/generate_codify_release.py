#!/usr/bin/env python3
"""Create or verify immutable Codify Flags and their Challenge bindings."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/codify"
FLAGS_DIR = LAB / "flags"
MANIFEST_DIR = FLAGS_DIR / "releases"
CREDENTIALS_DIR = LAB / "credentials" / "releases"
FLAG_RE = re.compile(r"^TTP[{][a-z2-7]{16}[}]$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)$")
CHALLENGES = (
    (ROOT / "challenges/codify-web/在线代码实验.md", ("user",)),
    (ROOT / "challenges/codify-root/备份任务.md", ("root",)),
)


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").lower().rstrip("=")
    return "TTP{" + token + "}"


def flag_answer_spans(content: str, path: Path) -> list[tuple[int, int, str]]:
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


def sync_challenge(path: Path, names: tuple[str, ...], values: dict[str, str], check: bool) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: codify$", content):
        raise SystemExit(f"{path.relative_to(ROOT)} is missing lab: codify")
    matches = flag_answer_spans(content, path)
    if len(matches) != len(names):
        raise SystemExit(f"{path.relative_to(ROOT)}: expected {len(names)} Flag Quiz answers, found {len(matches)}")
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

    manifest_path = MANIFEST_DIR / f"{args.version}.json"
    credentials_path = CREDENTIALS_DIR / f"{args.version}.json"
    if not credentials_path.is_file():
        raise SystemExit("missing immutable Codify credential manifest")
    credentials = json.loads(credentials_path.read_text(encoding="utf-8"))
    if credentials.get("lab") != "codify" or credentials.get("version") != args.version:
        raise SystemExit("Codify credential manifest Lab/version mismatch")
    if not credentials.get("joshua_password") or not credentials.get("root_password"):
        raise SystemExit("Codify credential manifest is incomplete")
    if credentials.get("root_password") != credentials.get("mysql_root_password"):
        raise SystemExit("Codify root and MySQL root passwords must match for the intended reuse path")

    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    elif args.check:
        raise SystemExit("missing immutable Codify Flag manifest")
    else:
        manifest = {
            "lab": "codify",
            "version": args.version,
            "format": "TTP{16 lowercase base32 characters}",
            "flags": {"user": new_flag(), "root": new_flag()},
            "locations": {"user": "/home/joshua/user.txt", "root": "/root/root.txt"},
            "stages": [
                "vm2_3_9_16_sandbox_escape_sqlite_bcrypt_ssh_joshua",
                "sudo_bash_glob_process_argument_disclosure_su_root"
            ]
        }
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    values = manifest.get("flags", {})
    if manifest.get("lab") != "codify" or manifest.get("version") != args.version:
        raise SystemExit("Codify Flag manifest Lab/version mismatch")
    if set(values) != {"user", "root"} or any(not isinstance(v, str) or not FLAG_RE.fullmatch(v) for v in values.values()):
        raise SystemExit("Codify manifest must contain exactly two valid TTP L33t Flags")
    if len(set(values.values())) != 2:
        raise SystemExit("Codify User and Root Flags must be distinct")

    for name, value in values.items():
        seed = FLAGS_DIR / f"{name}.txt"
        expected = value + "\n"
        if args.check:
            if not seed.is_file() or seed.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"Codify {name} target seed is out of sync")
        else:
            seed.write_text(expected, encoding="utf-8")

    for path, names in CHALLENGES:
        if not path.is_file():
            raise SystemExit(f"missing Challenge document: {path.relative_to(ROOT)}")
        sync_challenge(path, names, values, args.check)

    print(f"Codify {args.version}: {'verified' if args.check else 'synchronized'} two immutable Flags and credential reuse.")
    print("Flag and credential values are intentionally not printed.")


if __name__ == "__main__":
    main()
, body))
        hints = list(re.finditer(r"(?m)^hint: \\|$", body))
        if len(kinds) != 1 or len(answers) != 1 or len(hints) != 1:
            raise SystemExit(
                f"{path.relative_to(ROOT)} Quiz {index} must have exactly one kind, answer and Hint"
            )
        if kinds[0].group(1) == "flag":
            answer = answers[0]
            flags.append((block.start(1) + answer.start(1), block.start(1) + answer.end(1), answer.group(1)))
    return flags


def sync_challenge(path: Path, names: tuple[str, ...], values: dict[str, str], check: bool) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: codify$", content):
        raise SystemExit(f"{path.relative_to(ROOT)} is missing lab: codify")
    matches = flag_answer_spans(content, path)
    if len(matches) != len(names):
        raise SystemExit(f"{path.relative_to(ROOT)}: expected {len(names)} Flag Quiz answers, found {len(matches)}")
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

    manifest_path = MANIFEST_DIR / f"{args.version}.json"
    credentials_path = CREDENTIALS_DIR / f"{args.version}.json"
    if not credentials_path.is_file():
        raise SystemExit("missing immutable Codify credential manifest")
    credentials = json.loads(credentials_path.read_text(encoding="utf-8"))
    if credentials.get("lab") != "codify" or credentials.get("version") != args.version:
        raise SystemExit("Codify credential manifest Lab/version mismatch")
    if not credentials.get("joshua_password") or not credentials.get("root_password"):
        raise SystemExit("Codify credential manifest is incomplete")
    if credentials.get("root_password") != credentials.get("mysql_root_password"):
        raise SystemExit("Codify root and MySQL root passwords must match for the intended reuse path")

    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    elif args.check:
        raise SystemExit("missing immutable Codify Flag manifest")
    else:
        manifest = {
            "lab": "codify",
            "version": args.version,
            "format": "TTP{16 lowercase base32 characters}",
            "flags": {"user": new_flag(), "root": new_flag()},
            "locations": {"user": "/home/joshua/user.txt", "root": "/root/root.txt"},
            "stages": [
                "vm2_3_9_16_sandbox_escape_sqlite_bcrypt_ssh_joshua",
                "sudo_bash_glob_process_argument_disclosure_su_root"
            ]
        }
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    values = manifest.get("flags", {})
    if manifest.get("lab") != "codify" or manifest.get("version") != args.version:
        raise SystemExit("Codify Flag manifest Lab/version mismatch")
    if set(values) != {"user", "root"} or any(not isinstance(v, str) or not FLAG_RE.fullmatch(v) for v in values.values()):
        raise SystemExit("Codify manifest must contain exactly two valid TTP L33t Flags")
    if len(set(values.values())) != 2:
        raise SystemExit("Codify User and Root Flags must be distinct")

    for name, value in values.items():
        seed = FLAGS_DIR / f"{name}.txt"
        expected = value + "\n"
        if args.check:
            if not seed.is_file() or seed.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"Codify {name} target seed is out of sync")
        else:
            seed.write_text(expected, encoding="utf-8")

    for path, names in CHALLENGES:
        if not path.is_file():
            raise SystemExit(f"missing Challenge document: {path.relative_to(ROOT)}")
        sync_challenge(path, names, values, args.check)

    print(f"Codify {args.version}: {'verified' if args.check else 'synchronized'} two immutable Flags and credential reuse.")
    print("Flag and credential values are intentionally not printed.")


if __name__ == "__main__":
    main()
