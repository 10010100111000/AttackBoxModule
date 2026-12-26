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
print(f"Scanned {scanned} files for .ttp hierarchy and stale lab host references.")
for issue in violations[:100]:
    print("FAIL", issue)
if violations:
    raise SystemExit(1)
print("PASS: project hostnames use .ttp and at most 3 labels")
