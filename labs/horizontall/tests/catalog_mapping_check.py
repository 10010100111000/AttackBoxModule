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
    if machine.get("lab_ci_status") != "full_chain_ci":
        raise SystemExit("Horizontall must be full_chain_ci after independent player acceptance")

    expected_implemented = {
        "auth_session.password-reset",
        "command_injection.basic-rce",
        "deserialization.dependency-gadget",
        "information_disclosure.verbose-errors",
        "api_testing.api-recon",
    }
    if set(machine.get("implemented_skills", [])) != expected_implemented:
        raise SystemExit("Horizontall implemented skill mapping differs from the reviewed component set")
    if set(machine.get("validated_skills", [])) != expected_implemented:
        raise SystemExit("All five implemented Horizontall skills must be backed by the segmented player E2E")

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

    if machine.get("e2e_ci_status") != "passed":
        raise SystemExit("Horizontall segmented player E2E must be marked passed")
    if not machine.get("e2e_ci_evidence") or not machine.get("e2e_ci_commit"):
        raise SystemExit("Horizontall E2E evidence URL and commit are required")
    if machine.get("e2e_ci_type") != "dedicated_lab_segmented":
        raise SystemExit("Horizontall must record its separate Stage One and Root targets")

    print(
        "PASS: Horizontall catalog entry, validated skill IDs, Challenge paths and "
        "segmented player E2E evidence are consistent."
    )


if __name__ == "__main__":
    main()
