#!/usr/bin/env python3
"""Mandatory .ttp hostname guard; ignores third-party domains and test fixtures."""
import re
from pathlib import Path
from migrate_lab_domains import sources, migrate, HOST

ROOT = Path(__file__).resolve().parents[1]
violations = []
scanned = 0
for path in sources():
    scanned += 1
    text = path.read_text(encoding="utf-8", errors="replace")
    rel = path.relative_to(ROOT)
    for n, line in enumerate(text.splitlines(), 1):
        for domain in HOST.findall(line):
            if domain.lower().endswith(".ttp") and len(domain.split(".")) > 3:
                violations.append(f"{rel}:{n} {domain} (>3 layers)")
    if migrate(text, path) != text:
        violations.append(f"{rel}: stale project hostname; run scripts/migrate_lab_domains.py --apply")
# GitHub workflow YAML cannot be auto-pushed by the CI bot; check it
# separately so connector-authored workflow edits are also gate-enforced.
for path in sorted((ROOT / ".github/workflows").glob("*.yml")):
    text = path.read_text(encoding="utf-8", errors="replace")
    for n, line in enumerate(text.splitlines(), 1):
        for domain in HOST.findall(line):
            if domain.lower().endswith(".ttp") and len(domain.split(".")) > 3:
                violations.append(f"{path.relative_to(ROOT)}:{n} {domain} (>3 layers)")
    if migrate(text, path) != text:
        violations.append(f"{path.relative_to(ROOT)}: stale project hostname")
print(f"Scanned {scanned} content files and GitHub workflows for .ttp hostname policy.")
for issue in violations[:100]:
    print("FAIL", issue)
if violations:
    raise SystemExit(1)
print("PASS: project hostnames use .ttp and at most 3 labels")
