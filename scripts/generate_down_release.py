#!/usr/bin/env python3
"""Versioned CI-baked Down flag and synchronized Challenge answer."""
import argparse
import base64
import json
import pathlib
import re
import secrets

ROOT = pathlib.Path(__file__).resolve().parents[1]
FLAGS = ROOT / "labs/down/flags"
CHALLENGE = ROOT / "challenges/integrated/down/Down.md"
VERSION = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
FLAG = re.compile(r"TTP\{[a-z2-7]{16}\}")

def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION.fullmatch(version):
        raise SystemExit("Version must be numeric semver")
    releases = FLAGS / "releases"
    releases.mkdir(parents=True, exist_ok=True)
    target = releases / (version + ".json")
    if target.exists():
        manifest = json.loads(target.read_text())
        if manifest.get("version") != version or not FLAG.fullmatch(manifest.get("flag", "")):
            raise SystemExit("Invalid existing release")
        value = manifest["flag"]
    else:
        value = "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower() + "}"
        target.write_text(json.dumps({"version": version, "flag": value}, indent=2) + "\n")
    FLAGS.joinpath("user.txt").write_text(value + "\n")
    content = CHALLENGE.read_text()
    if not re.search(r"(?m)^lab: down$", content):
        raise SystemExit("Challenge lab binding mismatch")
    pattern = re.compile(r'(?m)^answer: "[^"]+"$')
    if len(pattern.findall(content)) != 1:
        raise SystemExit("Expected exactly one Challenge answer")
    CHALLENGE.write_text(pattern.sub(lambda _: 'answer: "' + value + '"', content))
    print("Down release " + version + ": Manifest, seed and Challenge synchronized")

if __name__ == "__main__":
    run()
