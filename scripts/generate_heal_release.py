#!/usr/bin/env python3
"""Validate the immutable Heal Flag release and cumulative Challenge answers."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "labs/heal/flags/releases/0.1.0.json"
FLAG_DIR = ROOT / "labs/heal/flags"
CHALLENGES = {
    "web": ROOT / "challenges/heal-web/Resume Builder.md",
    "user": ROOT / "challenges/heal-user/SSH Access.md",
    "root": ROOT / "challenges/heal-root/Service Maintenance.md",
}
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")


def main() -> None:
    release = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if release.get("lab") != "heal" or release.get("version") != "0.1.0":
        raise SystemExit("Unexpected Heal release identity")

    flags = release.get("flags", {})
    if set(flags) != {"web", "user", "root"}:
        raise SystemExit("Heal release must contain web, user, and root Flags")
    values = list(flags.values())
    if len(set(values)) != 3 or not all(FLAG_RE.fullmatch(value) for value in values):
        raise SystemExit("Heal release Flags must be unique TTP base32 values")

    for stage, value in flags.items():
        seed = FLAG_DIR / (stage + ".txt")
        if seed.read_text(encoding="utf-8") != value + "\n":
            raise SystemExit("Heal " + stage + " seed differs from the release manifest")

    order = ["web", "user", "root"]
    for stage, path in CHALLENGES.items():
        content = path.read_text(encoding="utf-8")
        answers = re.findall(r'(?m)^answer: "([^"]+)"$', content)
        expected = [flags[name] for name in order[: order.index(stage) + 1]]
        if answers != expected:
            raise SystemExit(str(path.relative_to(ROOT)) + ": cumulative answers differ from the release manifest")

    print("PASS: Heal 0.1.0 Web/User/Root seeds and cumulative Challenge answers match.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
