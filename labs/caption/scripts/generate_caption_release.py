#!/usr/bin/env python3
"""Generate or verify Caption's immutable release Flags and progressive Challenge answers."""

from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs" / "caption"
RELEASES = LAB / "flags" / "releases"
FLAG_RE = re.compile(r"^TTP\\{[a-z2-7]{16}\\}$")
CHALLENGES = {
    "web": (ROOT / "challenges/caption-cache-poisoning/Firewall Review.md", ["web"]),
    "user": (ROOT / "challenges/caption-file-traversal/Internal File Service.md", ["web", "proxy", "user"]),
    "root": (ROOT / "challenges/caption-thrift-command-injection/Log Processing Service.md", ["web", "proxy", "user", "root"]),
}


def new_manifest(version: str) -> dict:
    return {
        "schema_version": 1,
        "version": version,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "flags": {
            key: "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower() + "}"
            for key in ("web", "proxy", "user", "root")
        },
        "notes": (
            "Immutable Caption release. Web is the initial checkpoint; the User Challenge "
            "accumulates Web, Proxy and User Flags; the complete Root Challenge accumulates all four."
        ),
    }


def flag_answer_spans(content: str, path: Path) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    blocks = list(re.finditer(r"(?ms)^~~~quiz[ \\t]*\\n(.*?)^~~~[ \\t]*$", content))
    if not blocks:
        raise ValueError("%s: no Quiz blocks found" % path)
    for index, block in enumerate(blocks, start=1):
        body = block.group(1)
        kind = re.search(r"(?m)^kind:\\s*(question|flag)\\s*$", body)
        answers = list(re.finditer(r'(?m)^answer:\\s*"([^"]+)"\\s*$', body))
        if kind is None or len(answers) != 1:
            raise ValueError("%s: Quiz %d must have one kind and exactly one answer" % (path, index))
        if kind.group(1) == "flag":
            answer = answers[0]
            spans.append((block.start(1) + answer.start(1), block.start(1) + answer.end(1)))
    return spans


def read_challenge_flags(path: Path) -> list[str]:
    content = path.read_text(encoding="utf-8")
    spans = flag_answer_spans(content, path)
    return [content[start:end] for start, end in spans]


def update_challenge_flags(path: Path, expected: list[str], check: bool) -> None:
    content = path.read_text(encoding="utf-8")
    spans = flag_answer_spans(content, path)
    if len(spans) != len(expected):
        raise ValueError("%s: expected %d Flag Quiz answers, found %d" % (path, len(expected), len(spans)))

    updated = content
    for (start, end), flag in reversed(list(zip(spans, expected))):
        updated = updated[:start] + flag + updated[end:]

    if check:
        if updated != content:
            raise ValueError("%s: Flag answers are out of sync with release manifest" % path)
    else:
        path.write_text(updated, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="0.1.0")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / (args.version + ".json")
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("version") != args.version:
            raise SystemExit("Manifest version does not match requested release")
    elif args.check:
        raise SystemExit("Missing release manifest: " + str(manifest_path))
    else:
        manifest = new_manifest(args.version)
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\\n", encoding="utf-8")

    flags = manifest.get("flags", {})
    if set(flags) != {"web", "proxy", "user", "root"}:
        raise SystemExit("Manifest must contain exactly web, proxy, user and root")
    if len(set(flags.values())) != 4:
        raise SystemExit("Caption release Flags must be distinct")

    for key, flag in flags.items():
        if not isinstance(flag, str) or not FLAG_RE.fullmatch(flag):
            raise SystemExit("Invalid Flag format for " + key + ": expected TTP{16 lowercase base32 characters}")
        flag_path = LAB / "flags" / (key + ".txt")
        if args.check:
            if not flag_path.is_file() or flag_path.read_text(encoding="utf-8").strip() != flag:
                raise SystemExit("Flag file is out of sync: " + str(flag_path))
        else:
            flag_path.write_text(flag + "\\n", encoding="utf-8")

    for challenge_key, (challenge_path, flag_names) in CHALLENGES.items():
        if not challenge_path.is_file():
            raise SystemExit("Missing Challenge: " + str(challenge_path))
        expected = [flags[name] for name in flag_names]
        if args.check:
            if read_challenge_flags(challenge_path) != expected:
                raise SystemExit("Challenge Flag sequence is out of sync: " + str(challenge_path))
        else:
            update_challenge_flags(challenge_path, expected, check=False)

    print("Caption release %s %s: three progressive Challenges, cumulative Web/User/Root Flags verified" % (
        args.version, "verified" if args.check else "synchronized"
    ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
