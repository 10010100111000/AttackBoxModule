#!/usr/bin/env python3
"""Validate Horizontall's single-source writeup structure without generating output."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs" / "horizontall"
sys.path.insert(0, str(ROOT / "scripts"))

from sync_challenge_writeups import challenge_title, parse_mapping, parse_sections  # noqa: E402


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

    mapping = parse_mapping(LAB / "writeup-challenges.json")
    expected_mapping = {
        "horizontall-stage-one": ["user-flag"],
        "horizontall-stage-two": ["user-flag", "root-flag"],
    }
    if mapping != expected_mapping:
        raise SystemExit(
            "Challenge-to-stage mapping differs from the accepted two-Flag design"
        )

    manifest = json.loads(
        (LAB / "flags/releases/0.1.0.json").read_text(encoding="utf-8")
    )
    flag_names = manifest.get("flags", {})
    if not isinstance(flag_names, dict) or not {"user", "root"} <= set(flag_names):
        raise SystemExit("Versioned Flag manifest is missing User or Root Flag")
    if set(stages) != {"user-flag", "root-flag"}:
        raise SystemExit("Writeup stages must map to the two versioned Flag boundaries")

    for challenge in mapping:
        challenge_dir = ROOT / "challenges" / challenge
        title = challenge_title(challenge_dir, "horizontall")
        if not title.strip():
            raise SystemExit("{}: Challenge title must not be empty".format(challenge))

    print(
        "PASS: Horizontall COMMON/STAGE markers, stage order, Challenge mapping, "
        "Lab metadata and two-Flag manifest are consistent. No writeup files were generated."
    )


if __name__ == "__main__":
    main()
