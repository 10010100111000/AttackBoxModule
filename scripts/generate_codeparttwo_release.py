#!/usr/bin/env python3
"""Create/reuse immutable CodePartTwo Flags and sync Challenge answers."""
import argparse
import base64
import json
import pathlib
import re
import secrets

ROOT = pathlib.Path(__file__).resolve().parents[1]
FLAGS = ROOT / "labs/codeparttwo/flags"
PATHS = {
    ROOT / "challenges/codeparttwo-web/Online Runtime.md": ("web",),
    ROOT / "challenges/codeparttwo-user/Local Account.md": ("web", "user"),
    ROOT / "challenges/codeparttwo-root/Backup Custodian.md": ("web", "user", "root"),
}
FLAG_NAMES = ("web", "user", "root")


def fresh():
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode().rstrip("=").lower() + "}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", version):
        raise SystemExit("Version must be x.y.z")

    manifest = FLAGS / "releases" / (version + ".json")
    manifest.parent.mkdir(parents=True, exist_ok=True)
    if manifest.exists():
        data = json.loads(manifest.read_text())
        flags = data.get("flags", {})
        if data.get("version") != version:
            raise SystemExit("Manifest version mismatch")
    else:
        flags = {name: fresh() for name in FLAG_NAMES}
        while len(set(flags.values())) != len(FLAG_NAMES):
            flags = {name: fresh() for name in FLAG_NAMES}
        manifest.write_text(json.dumps({"version": version, "flags": flags}, indent=2) + "\n")

    if set(flags) != set(FLAG_NAMES):
        raise SystemExit("Manifest must contain web, user and root flags")
    if len(set(flags.values())) != len(FLAG_NAMES):
        raise SystemExit("Flags must be unique")
    if any(not isinstance(value, str) or not re.fullmatch(r"TTP\{[a-z2-7]{16}\}", value) for value in flags.values()):
        raise SystemExit("Invalid flag format")

    for name, value in flags.items():
        (FLAGS / (name + ".txt")).write_text(value + "\n")

    for challenge, names in PATHS.items():
        content = challenge.read_text()
        if not re.search(r"(?m)^lab: codeparttwo$", content):
            raise SystemExit("Missing Lab binding: " + str(challenge))
        answers = re.findall(r'(?m)^answer: "[^"]+"$', content)
        if len(answers) != len(names):
            raise SystemExit("Wrong quiz count in " + str(challenge))
        iterator = iter(names)
        content = re.sub(
            r'(?m)^answer: "[^"]+"$',
            lambda _: 'answer: "' + flags[next(iterator)] + '"',
            content,
        )
        challenge.write_text(content)

    print("CodePartTwo", version, "three immutable Flag seeds synchronized with three Challenges")


if __name__ == "__main__":
    main()
