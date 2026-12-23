#!/usr/bin/env python3
"""Check Shoppy Web-only scope, published image metadata, and evidence."""
import json
import re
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
assert "Clean replacement PR #400 full-chain E2E #51302249149 passed" in machine["note"]
assert machine["e2e_ci_commit"] == "ac6c490bdd1df4c06379795e2fcd23baa93f7659"
assert machine["e2e_ci_evidence"] == "https://github.com/10010100111000/AttackBoxModule/actions/runs/51302249149"
assert machine["e2e_ci_workflow"] == ".github/workflows/shoppy-e2e.yml"
workflow = (root / machine["e2e_ci_workflow"]).read_text(encoding="utf-8")
assert "verify_shoppy_preflight.js" in workflow
assert "github.event.action == 'labeled'" in workflow
assert "github.event.label.name == 'g3.5-pass'" in workflow
assert "inputs.run_full_e2e == true" in workflow
wait_page = (root / "labs/shoppy/app/views/index.ejs").read_text(encoding="utf-8")
wait_css = (root / "labs/shoppy/public/css/shoppy.css").read_text(encoding="utf-8")
source_notices = (root / "labs/shoppy/SOURCE-NOTICES.md").read_text(encoding="utf-8")
assert 'Theme by <a href="https://themewagon.com/"' in wait_page
assert "background.jpg" in wait_css
assert (root / "labs/shoppy/public/images/background.jpg").is_file()
assert "technext/Imminent" in source_notices
assert "ThemeWagon" in source_notices
server = (root / "labs/shoppy/app/server.js").read_text(encoding="utf-8")
assert "this.username == '" in server and "this.password == '" in server
assert "this.username ===" not in server and "this.password ===" not in server
assert "User.find({ $where: whereExpr })" in server
assert image["status"] == "versioned"
version = image["published_image_version"]
assert re.fullmatch(r"\d+\.\d+\.\d+", version)
assert image["published_image"] == f"ghcr.io/10010100111000/attackbox-labs:shoppy-v{version}"
assert image["published_image_immutable_tag"] == (
    "ghcr.io/10010100111000/attackbox-labs:shoppy-sha-" + image["published_commit"][:12]
)
assert len(image["published_commit"]) == 40
assert re.fullmatch(r"sha256:[0-9a-f]{64}", image["published_image_digest"])

inventory = (root / "docs/EXISTING_WEB_LAB_INVENTORY.md").read_text(encoding="utf-8")
passed = inventory.split("## 已通过 E2E（统一或 Lab 专用）", 1)[1].split("## 其余 main Lab", 1)[0]
pending = inventory.split("## 其余 main Lab", 1)[1]
assert "| Shoppy |" in passed
assert "| Shoppy |" not in pending
shoppy_passed_rows = [line for line in passed.splitlines() if line.startswith("| Shoppy |")]
assert len(shoppy_passed_rows) == 1 and "51302249149" in shoppy_passed_rows[0]

coverage = (root / "docs/LAB_SKILL_COVERAGE.md").read_text(encoding="utf-8")
shoppy_rows = [line for line in coverage.splitlines() if line.startswith("| **shoppy** |")]
assert len(shoppy_rows) == 1
assert all(skill in shoppy_rows[0] for skill in expected_skills)
assert "E2E 通过" in shoppy_rows[0]


print("ALL_SHOPPY_CATALOG_CHECKS_PASSED")
