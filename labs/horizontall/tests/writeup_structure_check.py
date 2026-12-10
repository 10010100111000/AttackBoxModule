#!/usr/bin/env python3
"""Validate the internal Horizontall writeup draft without publishing generated Challenge writeups."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs" / "horizontall"
sys.path.insert(0, str(ROOT / "scripts"))

from sync_challenge_writeups import challenge_title, parse_sections  # noqa: E402


def main() -> None:
    common, stages = parse_sections(
        (LAB / "writeup.md").read_text(encoding="utf-8")
    )
    if not common.strip():
        raise SystemExit("COMMON writeup section must not be empty")

    expected_stage_order = ["user-flag", "root-flag"]
    if list(stages) != expected_stage_order:
        raise SystemExit(
            "Expected ordered writeup stages {}, found {}".format(
                expected_stage_order, list(stages)
            )
        )

    manifest = json.loads(
        (LAB / "flags/releases/0.1.0.json").read_text(encoding="utf-8")
    )
    flag_names = manifest.get("flags", {})
    if not isinstance(flag_names, dict) or not {"user", "root"} <= set(flag_names):
        raise SystemExit("Versioned Flag manifest is missing User or Root Flag")
    if set(stages) != {"user-flag", "root-flag"}:
        raise SystemExit("Writeup stages must map to the two versioned Flag boundaries")

    challenges = {
        "horizontall-stage-one": ROOT / "challenges/horizontall-stage-one",
        "horizontall-stage-two": ROOT / "challenges/horizontall-stage-two",
    }
    for challenge, challenge_dir in challenges.items():
        title = challenge_title(challenge_dir, "horizontall")
        if not title.strip():
            raise SystemExit("{}: Challenge title must not be empty".format(challenge))
        if not any(path.is_file() for path in challenge_dir.glob("*.md")):
            raise SystemExit("{}: Challenge body is missing".format(challenge))

    # The master writeup is intentionally an internal draft. Do not add
    # writeup-challenges.json until the player-side Flag stages are accepted;
    # the global sync workflow would otherwise publish incomplete writeups.
    if (LAB / "writeup-challenges.json").exists():
        raise SystemExit("Do not opt Horizontall into generated Challenge writeups before manual acceptance")

    print(
        "PASS: Horizontall internal COMMON/STAGE draft, stage order, Challenge bodies "
        "and two-Flag manifest are consistent. Generated Challenge writeups remain disabled pending manual E2E."
    )


if __name__ == "__main__":
    main()
