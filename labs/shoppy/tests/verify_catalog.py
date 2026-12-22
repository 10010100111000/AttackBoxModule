#!/usr/bin/env python3
"""Check Shoppy's published catalog metadata against its verified Web-only scope."""
import json
from pathlib import Path

root = Path(".")
curriculum = json.loads((root / "catalog/web-curriculum.json").read_text(encoding="utf-8"))
images = json.loads((root / "catalog/lab-images.json").read_text(encoding="utf-8"))
machine = next(item for item in curriculum["machines"] if item["id"] == "shoppy")
image = next(item for item in images["images"] if item["slug"] == "shoppy")

expected_skills = [
    "nosql.syntax-injection",
    "auth_session.login-bypass",
    "information_disclosure.authenticated-private-resource",
]
assert machine["lab_ci_status"] == "full_chain_ci"
assert machine["e2e_ci_status"] == "passed"
assert machine["validated_skills"] == expected_skills
assert machine["implemented_skills"] == expected_skills
assert machine["e2e_ci_workflow"] == ".github/workflows/shoppy-e2e.yml"
assert len(machine["e2e_ci_commit"]) == 40
assert machine["e2e_ci_evidence"].startswith("https://github.com/10010100111000/AttackBoxModule/actions/runs/")
assert image["status"] == "unpublished"
assert image["published_image"] is None
assert image["published_image_digest"] is None

inventory = (root / "docs/EXISTING_WEB_LAB_INVENTORY.md").read_text(encoding="utf-8")
passed = inventory.split("## 已通过 E2E（统一或 Lab 专用）", 1)[1].split("## 其余 main Lab", 1)[0]
pending = inventory.split("## 其余 main Lab", 1)[1]
assert "| Shoppy |" in passed
assert "| Shoppy |" not in pending

coverage = (root / "docs/LAB_SKILL_COVERAGE.md").read_text(encoding="utf-8")
shoppy_rows = [line for line in coverage.splitlines() if line.startswith("| **shoppy** |")]
assert len(shoppy_rows) == 1
assert all(skill in shoppy_rows[0] for skill in expected_skills)
assert "E2E 通过" in shoppy_rows[0]

print("ALL_SHOPPY_CATALOG_CHECKS_PASSED")
