#!/usr/bin/env python3
"""Keep Horizontall's curriculum mapping honest until player-side E2E is accepted."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CATALOG = ROOT / "catalog" / "web-curriculum.json"
COMPETENCIES = ROOT / "catalog" / "web-competencies.json"


def main() -> None:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    competencies = json.loads(COMPETENCIES.read_text(encoding="utf-8"))

    matches = [item for item in catalog["machines"] if item.get("id") == "horizontall"]
    if len(matches) != 1:
        raise SystemExit(f"Expected one Horizontall curriculum record, found {len(matches)}")

    machine = matches[0]
    if machine.get("path") != "labs/horizontall":
        raise SystemExit("Horizontall catalog path does not match the Lab directory")
    if machine.get("lab_ci_status") != "partial":
        raise SystemExit("Horizontall must remain partial until its player-side chain is accepted")
    if machine.get("validated_skills") != []:
        raise SystemExit("Unverified Horizontall skills must not count as validated coverage")

    expected_implemented = {
        "auth_session.password-reset",
        "command_injection.basic-rce",
        "deserialization.dependency-gadget",
        "information_disclosure.verbose-errors",
        "api_testing.api-recon",
    }
    if set(machine.get("implemented_skills", [])) != expected_implemented:
        raise SystemExit("Horizontall implemented skill mapping differs from the reviewed component set")

    known_skills = {
        skill["id"]
        for topic in competencies["topics"]
        for skill in topic.get("skills", [])
    }
    unknown = sorted(set(machine.get("implemented_skills", [])) - known_skills)
    if unknown:
        raise SystemExit("Unknown implemented skill IDs: " + ", ".join(unknown))

    known_categories = {category["id"] for category in catalog["categories"]}
    categories = [machine.get("primary_category"), *machine.get("secondary_categories", [])]
    missing_categories = sorted(set(categories) - known_categories)
    if missing_categories:
        raise SystemExit("Unknown curriculum categories: " + ", ".join(missing_categories))

    for slug in machine.get("challenge_slugs", []):
        if not (ROOT / slug).is_file():
            raise SystemExit("Catalog Challenge path does not exist: " + slug)

    if machine.get("e2e_ci_status") != "configured":
        raise SystemExit("Horizontall must remain configured, not E2E-passed")
    if machine.get("e2e_ci_evidence"):
        raise SystemExit("Do not attach full-chain E2E evidence before it exists")

    print(
        "PASS: Horizontall catalog entry, implemented skill IDs, Challenge paths and "
        "partial/unverified status are consistent."
    )


if __name__ == "__main__":
    main()
