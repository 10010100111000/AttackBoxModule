#!/usr/bin/env python3
"""Generate immutable Previous release Flags and synchronize Challenge answers."""
from __future__ import annotations
import argparse
import base64
import json
import pathlib
import re
import secrets

ROOT = pathlib.Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/previous"
FLAGS = LAB / "flags"
RELEASES = FLAGS / "releases"
VERSION = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
FLAG = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
STAGES = ("web", "file", "user", "root")
SEEDS = {"web": "web.txt", "file": "flag2.txt", "user": "user.txt", "root": "root.txt"}
CHALLENGES = {
    ROOT / "challenges/previous-integrated/Previous.md": STAGES,
    ROOT / "challenges/previous-docs-access/Docs.md": ("web",),
    ROOT / "challenges/previous-file-read/Download.md": ("web", "file"),
    ROOT / "challenges/previous-linux-foothold/SSH.md": ("web", "file", "user"),
    ROOT / "challenges/previous-linux-root/Terraform.md": ("web", "file", "user", "root"),
}

def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower()
    return "TTP{" + token + "}"

def sync_answers(path: pathlib.Path, flags: dict[str, str], stages: tuple[str, ...]) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: previous$", content):
        raise SystemExit(f"Invalid Lab binding in {path}")
    answer = re.compile(r'(?m)^answer: "[^"]+"$')
    if len(answer.findall(content)) != len(stages):
        raise SystemExit(f"Expected {len(stages)} Quiz answers in {path}")
    iterator = iter(stages)
    path.write_text(
        answer.sub(lambda _: 'answer: "' + flags[next(iterator)] + '"', content),
        encoding="utf-8",
    )

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION.fullmatch(version):
        raise SystemExit("Version must use numeric x.y.z")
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
        raise SystemExit("Previous release must contain four distinct Flags")
    if not all(isinstance(value, str) and FLAG.fullmatch(value) for value in flags.values()):
        raise SystemExit("Malformed Previous release Flag")
    for stage, filename in SEEDS.items():
        (FLAGS / filename).write_text(flags[stage] + "\n", encoding="utf-8")
    for path, stages in CHALLENGES.items():
        sync_answers(path, flags, stages)
    print(f"Previous {version}: {action}; four image seeds, Manifest and five Challenge files synchronized")

if __name__ == "__main__":
    main()
