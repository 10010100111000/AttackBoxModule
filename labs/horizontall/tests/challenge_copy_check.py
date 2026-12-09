#!/usr/bin/env python3
"""Guard public Challenge copy against revealing the intended solution path."""
from __future__ import annotations

import json
import re
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = LAB_ROOT.parents[1]
MANIFEST = json.loads((LAB_ROOT / "flags/releases/0.1.0.json").read_text(encoding="utf-8"))
MAPPING = json.loads((LAB_ROOT / "writeup-challenges.json").read_text(encoding="utf-8"))

CHALLENGES = {
    "horizontall-stage-one": REPO_ROOT / "challenges/horizontall-stage-one/Horizontall.md",
    "horizontall-stage-two": REPO_ROOT / "challenges/horizontall-stage-two/Follow-up Assessment.md",
}
FLAG_IDS = {
    "user-flag": MANIFEST["flags"]["user"],
    "root-flag": MANIFEST["flags"]["root"],
}
FORBIDDEN = (
    "strapi", "laravel", "ignition", "cve-", "ssh", "port forwarding",
    "command injection", "deserialization", "phar", "password reset",
    "plugin install", "api-prod", "authorized_keys", "127.0.0.1",
    "user.txt", "root.txt", "service account", "administrator",
)


def main() -> None:
    declared = MAPPING["challenges"]
    for challenge_id, path in CHALLENGES.items():
        text = path.read_text(encoding="utf-8")
        lowered = text.casefold()
        leaked = [term for term in FORBIDDEN if term.casefold() in lowered]
        if leaked:
            raise SystemExit(f"{path}: public copy contains solution-path terms: {', '.join(leaked)}")

        quiz_blocks = re.findall(r"~~~quiz\s*\n(.*?)\n~~~", text, flags=re.S)
        expected_ids = declared.get(challenge_id)
        if expected_ids is None:
            raise SystemExit(f"Missing flag mapping for {challenge_id}")
        if len(quiz_blocks) != len(expected_ids):
            raise SystemExit(
                f"{path}: expected {len(expected_ids)} quiz blocks, found {len(quiz_blocks)}"
            )

        answers = []
        for block in quiz_blocks:
            prompt = re.search(r"(?ms)^prompt:\s*\|\s*\n(.*?)(?=^answer:)", block)
            answer = re.search(r'(?m)^answer:\s*"([^"]+)"\s*$', block)
            if not prompt or not answer:
                raise SystemExit(f"{path}: malformed flag quiz")
            if prompt.group(1).strip() != "提交本阶段要求的 Flag。":
                raise SystemExit(f"{path}: quiz prompt contains a hint or non-neutral wording")
            answers.append(answer.group(1))

        expected_answers = [FLAG_IDS[name] for name in expected_ids]
        if answers != expected_answers:
            raise SystemExit(f"{path}: quiz answers do not match the declared Flag mapping")

    print("Challenge copy is neutral; all multi-Flag quiz answers match the release manifest.")


if __name__ == "__main__":
    main()
