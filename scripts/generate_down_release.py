#!/usr/bin/env python3
"""Generate immutable CI-baked Down four-stage Flags and synchronize all Challenges."""
from __future__ import annotations

import argparse
import base64
import json
import pathlib
import re
import secrets

ROOT = pathlib.Path(__file__).resolve().parents[1]
FLAGS = ROOT / "labs/down/flags"
RELEASES = FLAGS / "releases"
VERSION = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
FLAG = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
STAGES = ("flag01", "flag02", "user", "root")
CHALLENGES = {
    ROOT / "challenges/integrated/down/Down.md": STAGES,
    ROOT / "challenges/file-security/down/source-review.md": ("flag01",),
    ROOT / "challenges/command-injection/down/tcp-shell.md": ("flag02",),
    ROOT / "challenges/network-services/down/ssh-credential.md": ("user",),
    ROOT / "challenges/linux-privilege-escalation/down/vault-recovery.md": ("root",),
}


def new_flag() -> str:
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower() + "}"


def sync_challenge(path: pathlib.Path, flags: dict[str, str], names: tuple[str, ...]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: down$", content):
        raise SystemExit(f"Invalid Lab binding in {path}")
    answer = re.compile(r'(?m)^answer: "[^"]+"$')
    if len(answer.findall(content)) != len(names):
        raise SystemExit(f"Expected {len(names)} quiz answers in {path}")
    iterator = iter(names)
    path.write_text(answer.sub(lambda _: f'answer: "{flags[next(iterator)]}"', content), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION.fullmatch(version):
        raise SystemExit("Version must use numeric x.y.z")
    if tuple(map(int, version.split("."))) < (0, 3, 0):
        raise SystemExit("0.1.x and 0.2.x are historical layouts; use >= 0.3.0")

    RELEASES.mkdir(parents=True, exist_ok=True)
    manifest_path = RELEASES / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags")
        if manifest.get("version") != version or not isinstance(flags, dict):
            raise SystemExit("Existing release has a mismatched schema/version")
        action = "reused"
    else:
        flags = {stage: new_flag() for stage in STAGES}
        while len(set(flags.values())) != len(STAGES):
            flags = {stage: new_flag() for stage in STAGES}
        manifest = {"version": version, "flags": flags}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"

    if set(flags) != set(STAGES) or len(set(flags.values())) != len(STAGES):
        raise SystemExit("Down release must contain four distinct stage Flags")
    if not all(isinstance(flag, str) and FLAG.fullmatch(flag) for flag in flags.values()):
        raise SystemExit("Malformed Down release Flag")
    for stage in STAGES:
        (FLAGS / f"{stage}.txt").write_text(flags[stage] + "\n", encoding="utf-8")
    for path, names in CHALLENGES.items():
        sync_challenge(path, flags, names)
    print(f"Down {version}: {action}; four image seeds, five Challenge files synchronized")


if __name__ == "__main__":
    main()
