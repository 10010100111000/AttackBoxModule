#!/usr/bin/env python3
"""Check Mailroom's versioned Flag manifest against seed files and Challenge answers."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "labs/mailroom/flags/releases/1.0.0.json"
USER_SEED = ROOT / "labs/mailroom/flags/user.txt"
ROOT_SEED = ROOT / "labs/mailroom/flags/root.txt"
WEB = ROOT / "challenges/mailroom-web/Mailroom Web.md"
ROOT_CHALLENGE = ROOT / "challenges/mailroom-root/Mailroom Root.md"


def flag_answers(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(r"~~~quiz(.*?)~~~", text, re.S)
    answers = []
    for block in blocks:
        if re.search(r"(?m)^kind:\s*flag\s*$", block):
            match = re.search(r'(?m)^answer:\s*"([^"]+)"\s*$', block)
            if not match:
                raise SystemExit(f"{path}: Flag Quiz is missing a quoted answer")
            answers.append(match.group(1))
    return answers


def main() -> None:
    release = json.loads(MANIFEST.read_text(encoding="utf-8"))
    flags = release["flags"]
    user = flags["user"]["value"]
    root = flags["root"]["value"]

    for key, value in (("user", user), ("root", root)):
        if not re.fullmatch(r"TTP\{[A-Za-z0-9_-]{8,64}\}", value):
            raise SystemExit(f"Invalid {key} Flag format")
    if user == root:
        raise SystemExit("User and Root Flags must be distinct")

    if USER_SEED.read_text(encoding="utf-8").strip() != user:
        raise SystemExit("User seed differs from the release manifest")
    if ROOT_SEED.read_text(encoding="utf-8").strip() != root:
        raise SystemExit("Root seed differs from the release manifest")
    if flag_answers(WEB) != [user]:
        raise SystemExit("Web Challenge Flag answers do not match the release manifest")
    if flag_answers(ROOT_CHALLENGE) != [user, root]:
        raise SystemExit("Root Challenge Flag answers do not match the release manifest")

    print(f"PASS: Mailroom v{release['version']} manifest, seed files and Challenge answers agree")


if __name__ == "__main__":
    main()
