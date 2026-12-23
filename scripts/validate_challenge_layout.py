#!/usr/bin/env python3
"""Validate the repository-wide Challenge file layout and directory slugs."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHALLENGES = ROOT / "challenges"


def main() -> int:
    bodies = [
        path for path in CHALLENGES.rglob("*.md")
        if path.name.lower() not in {"readme.md", "writeup.md"}
    ]
    slugs: set[str] = set()
    errors: list[str] = []

    for path in sorted(bodies):
        relative = path.relative_to(CHALLENGES)
        if len(relative.parts) != 2:
            errors.append(f"{relative}: Challenge body must use challenges/<slug>/<title>.md")
            continue

        slug = relative.parts[0]
        if re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) is None:
            errors.append(f"{relative}: invalid Challenge directory slug")
            continue

        if slug in slugs:
            errors.append(f"{relative}: multiple Challenge bodies share directory slug {slug}")
            continue

        slugs.add(slug)

    if errors:
        print("CHALLENGE LAYOUT VALIDATION FAILED:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"PASS: {len(bodies)} Challenge bodies use valid unique directory slugs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
