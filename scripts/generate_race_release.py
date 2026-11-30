#!/usr/bin/env python3
import argparse
import base64
import json
import pathlib
import re
import secrets

ROOT = pathlib.Path(__file__).resolve().parents[1]
PATTERN = re.compile(r"TTP\{[a-z2-7]{16}\}")

def new_flag():
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode("ascii").lower().rstrip("=") + "}"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", args.version):
        raise SystemExit("version must be a semantic x.y.z release")
    flags_dir = ROOT / "labs/race/flags"
    manifest_dir = flags_dir / "releases"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = manifest_dir / f"{args.version}.json"

    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text())
        if manifest.get("version") != args.version:
            raise SystemExit("manifest version mismatch")
        flags = manifest.get("flags", {})
        if set(flags) != {"user", "root"} or any(not PATTERN.fullmatch(v) for v in flags.values()) or flags["user"] == flags["root"]:
            raise SystemExit("existing Race release manifest is invalid")
    else:
        flags = {"user": new_flag(), "root": new_flag()}
        while flags["user"] == flags["root"]:
            flags["root"] = new_flag()
        manifest = {"lab": "race", "version": args.version, "flags": flags}

    (flags_dir / "user.txt").write_text(flags["user"] + "\n")
    (flags_dir / "root.txt").write_text(flags["root"] + "\n")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")

    challenge_path = ROOT / "challenges/integrated/race/Race.md"
    challenge = challenge_path.read_text()
    answers = list(re.finditer(r'(?m)^answer:\s*"([^"]+)"$', challenge))
    if len(answers) != 2:
        raise SystemExit("Race Challenge must contain exactly User and Root Flag answers")
    replacements = [flags["user"], flags["root"]]
    for match, value in reversed(list(zip(answers, replacements))):
        challenge = challenge[:match.start(1)] + value + challenge[match.end(1):]
    challenge_path.write_text(challenge)

    actual_answers = re.findall(r'(?m)^answer:\s*"([^"]+)"$', challenge)
    if actual_answers != [flags["user"], flags["root"]]:
        raise SystemExit("Race Challenge answers do not match the release manifest")
    for name in ("user", "root"):
        if (flags_dir / f"{name}.txt").read_text().strip() != flags[name]:
            raise SystemExit(f"{name} seed does not match manifest")
    print(f"Race {args.version}: manifest, User/Root seeds and Challenge answers synchronized")

if __name__ == "__main__":
    main()
