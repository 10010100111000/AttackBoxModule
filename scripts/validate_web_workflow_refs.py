#!/usr/bin/env python3
"""Validate that Web curriculum E2E workflow references resolve to real files."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog/web-curriculum.json"


def main() -> int:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    errors: list[str] = []
    checked = 0

    for machine in catalog.get("machines", []):
        status = machine.get("e2e_ci_status", "pending")
        if status not in {"configured", "passed"}:
            continue

        workflow = machine.get("e2e_ci_workflow")
        if not isinstance(workflow, str) or not workflow.startswith(".github/workflows/"):
            errors.append(f'{machine.get("id", "<unknown>")}: invalid workflow path {workflow!r}')
            continue

        path = Path(workflow)
        if path.is_absolute() or ".." in path.parts:
            errors.append(f'{machine.get("id", "<unknown>")}: unsafe workflow path {workflow!r}')
            continue

        target = (ROOT / path).resolve()
        try:
            target.relative_to(ROOT)
        except ValueError:
            errors.append(f'{machine.get("id", "<unknown>")}: workflow path escapes repository')
            continue

        checked += 1
        if not target.is_file():
            errors.append(f'{machine.get("id", "<unknown>")}: missing workflow {workflow}')

    if errors:
        print("WEB CURRICULUM WORKFLOW REFERENCES FAILED:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"PASS: {checked} configured/passed Web Lab workflow references resolve")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
