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
        if set(flags) != {"web", "user", "root"} or any(not PATTERN.fullmatch(v) for v in flags.values()) or len(set(flags.values())) != 3:
            raise SystemExit("existing Race release manifest is invalid")
    else:
        flags = {"web": new_flag(), "user": new_flag(), "root": new_flag()}
        while len(set(flags.values())) != 3:
            flags = {"web": new_flag(), "user": new_flag(), "root": new_flag()}
        manifest = {"lab": "race", "version": args.version, "flags": flags}

    for name in ("web", "user", "root"):
        (flags_dir / f"{name}.txt").write_text(flags[name] + "\n")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")

    challenge_path = ROOT / "challenges/race/系统维护审计.md"
    challenge = challenge_path.read_text()
    answers = list(re.finditer(r'(?m)^answer:\s*"([^"]+)"$', challenge))
    if len(answers) != 3:
        raise SystemExit("Race Challenge must contain exactly Web, User and Root Flag answers")
    replacements = [flags["web"], flags["user"], flags["root"]]
    for match, value in reversed(list(zip(answers, replacements))):
        challenge = challenge[:match.start(1)] + value + challenge[match.end(1):]
    challenge_path.write_text(challenge)

    web_challenge_path = ROOT / "challenges/race-web/内容管理审查.md"
    web_challenge = web_challenge_path.read_text()
    web_answers = list(re.finditer(r'(?m)^answer:\s*"([^"]+)"$', web_challenge))
    if len(web_answers) != 1:
        raise SystemExit("Race Web Challenge must contain exactly one Web Flag answer")
    match = web_answers[0]
    web_challenge = web_challenge[:match.start(1)] + flags["web"] + web_challenge[match.end(1):]
    web_challenge_path.write_text(web_challenge)

    actual_answers = re.findall(r'(?m)^answer:\s*"([^"]+)"$', challenge)
    actual_web_answers = re.findall(r'(?m)^answer:\s*"([^"]+)"$', web_challenge)
    if actual_answers != [flags["web"], flags["user"], flags["root"]] or actual_web_answers != [flags["web"]]:
        raise SystemExit("Race Challenge answers do not match the release manifest")
    print(f"Race {args.version}: Web/User/Root seeds and both Challenge files synchronized")

if __name__ == "__main__":
    main()
