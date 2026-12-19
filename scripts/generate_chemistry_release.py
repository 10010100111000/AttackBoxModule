#!/usr/bin/env python3
"""Generate/reuse immutable Chemistry Flags and synchronize image and Challenges."""
from __future__ import annotations

import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/chemistry"
FLAGS = LAB / "flags"
MANIFESTS = FLAGS / "releases"
CHALLENGES = {
    "web": ROOT / "challenges/chemistry-web/CIF Analyzer.md",
    "user_root": ROOT / "challenges/chemistry-linux/Monitoring Dashboard.md",
}
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"


def sync_answers(path: Path, values: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: chemistry$", content):
        raise SystemExit(f"Challenge is not mapped to Chemistry: {path}")
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != len(values):
        raise SystemExit(f"{path} must contain exactly {len(values)} Flag answers")
    for match, value in reversed(list(zip(matches, values))):
        content = content[:match.start(1)] + value + content[match.end(1):]
    path.write_text(content, encoding="utf-8")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be numeric semver, e.g. 1.0.0")

    MANIFESTS.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFESTS / f"{args.version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        values = manifest.get("flags", {})
        if manifest.get("lab") != "chemistry" or manifest.get("version") != args.version:
            raise SystemExit("Chemistry release manifest Lab/version mismatch")
        if set(values) != {"web", "user", "root"} or any(not isinstance(values[k], str) or not FLAG_RE.fullmatch(values[k]) for k in ("web", "user", "root")):
            raise SystemExit("Chemistry manifest must contain three valid Flags")
        if len(set(values.values())) != 3:
            raise SystemExit("Chemistry release Flags must be distinct")
        action = "reused"
    else:
        values = {"web": new_flag(), "user": new_flag(), "root": new_flag()}
        manifest = {
            "lab": "chemistry",
            "version": args.version,
            "format": "TTP{16-lowercase-base32}",
            "flags": values,
            "locations": {
                "web": "/home/app/web.txt",
                "user": "/home/rosa/user.txt",
                "root": "/root/root.txt"
            },
            "notes": "Static release values are baked into the target image; startup never generates or rotates Flags."
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    for name, value in values.items():
        (FLAGS / f"{name}.txt").write_text(value + "\n", encoding="utf-8")
    sync_answers(CHALLENGES["web"], [values["web"]])
    sync_answers(CHALLENGES["user_root"], [values["user"], values["root"]])

    print(f"Chemistry release {args.version}: {action}; three image goals and Challenge answers synchronized.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
