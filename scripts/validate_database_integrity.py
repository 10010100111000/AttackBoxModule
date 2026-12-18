#!/usr/bin/env python3
"""Validate database integrity contracts and run the selected Lab's runtime check."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "catalog" / "database-integrity.json"
VALID_STATES = {"seeded", "intentionally_empty", "runtime_created"}
DB_SIGNAL = re.compile(
    r"\b(mysql|mariadb|postgres(?:ql)?|sqlite3?|mongodb|mongo|"
    r"sqlalchemy|pymysql|psycopg|mysqli|mongoose|sequelize|typeorm|knex)\b|"
    r"sqlite:///|jdbc:h2:|DB_CONNECTION\s*=",
    re.IGNORECASE,
)
SOURCE_SUFFIXES = {
    ".py", ".php", ".js", ".ts", ".java", ".go", ".sql", ".sh",
    ".yml", ".yaml", ".json", ".ini", ".conf", ".cnf",
}


def load_registry() -> dict:
    try:
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Cannot read database integrity registry: {exc}")
    if data.get("schema_version") != 1:
        raise SystemExit("Unsupported database integrity registry schema_version")
    return data


def database_signal(lab: str) -> bool:
    directory = ROOT / "labs" / lab
    dockerfile = directory / "Dockerfile"
    if dockerfile.is_file() and DB_SIGNAL.search(dockerfile.read_text(encoding="utf-8", errors="replace")):
        return True
    ignored = {"vendor", "node_modules", ".git", "__pycache__", "dist", "build"}
    for path in directory.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in SOURCE_SUFFIXES:
            continue
        if any(part in ignored for part in path.parts):
            continue
        if path.stat().st_size > 512 * 1024:
            continue
        try:
            source = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if DB_SIGNAL.search(source):
            return True
    return False


def validate_registry(data: dict) -> tuple[dict[str, dict], dict[str, str], dict[str, str]]:
    contracts = data.get("contracts")
    pending = data.get("legacy_pending")
    not_database_backed = data.get("not_database_backed", [])
    if (not isinstance(contracts, list) or not isinstance(pending, list)
            or not isinstance(not_database_backed, list)):
        raise SystemExit("Registry must contain contracts, legacy_pending and not_database_backed arrays")

    by_lab: dict[str, dict] = {}
    pending_by_lab: dict[str, str] = {}
    not_database_by_lab: dict[str, str] = {}
    for contract in contracts:
        lab = contract.get("lab")
        if not isinstance(lab, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", lab):
            raise SystemExit(f"Invalid contract Lab slug: {lab!r}")
        if lab in by_lab or lab in pending_by_lab or lab in not_database_by_lab:
            raise SystemExit(f"Duplicate database inventory entry: {lab}")
        lab_dir = ROOT / "labs" / lab
        if not (lab_dir / "Dockerfile").is_file():
            raise SystemExit(f"Database contract references a missing Lab Dockerfile: {lab}")
        script = contract.get("script")
        if not isinstance(script, str) or not script.startswith(f"labs/{lab}/"):
            raise SystemExit(f"{lab}: script must be inside labs/{lab}/")
        script_path = ROOT / script
        if not script_path.is_file():
            raise SystemExit(f"{lab}: runtime contract script is missing: {script}")
        if contract.get("engine") not in {"sqlite", "mysql", "mariadb", "postgresql", "mariadb+sqlite"}:
            raise SystemExit(f"{lab}: unsupported database engine {contract.get('engine')!r}")
        tables = contract.get("tables")
        if not isinstance(tables, list) or not tables:
            raise SystemExit(f"{lab}: at least one table invariant is required")
        seen_tables = set()
        for table in tables:
            name = table.get("name")
            state = table.get("state")
            if not isinstance(name, str) or not name or name in seen_tables:
                raise SystemExit(f"{lab}: invalid or duplicate table name {name!r}")
            seen_tables.add(name)
            if state not in VALID_STATES:
                raise SystemExit(f"{lab}.{name}: invalid state {state!r}")
            if state == "seeded":
                minimum = table.get("minimum_rows")
                if not isinstance(minimum, int) or minimum < 1:
                    raise SystemExit(f"{lab}.{name}: seeded tables require minimum_rows >= 1")
            else:
                if not isinstance(table.get("reason"), str) or not table["reason"].strip():
                    raise SystemExit(f"{lab}.{name}: empty/runtime-created tables require a reason")
                if not isinstance(table.get("created_by"), str) or not table["created_by"].strip():
                    raise SystemExit(f"{lab}.{name}: empty/runtime-created tables require created_by")
        by_lab[lab] = contract

    for item in pending:
        lab = item.get("lab")
        reason = item.get("reason")
        if not isinstance(lab, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", lab):
            raise SystemExit(f"Invalid pending Lab slug: {lab!r}")
        if lab in by_lab or lab in pending_by_lab or lab in not_database_by_lab:
            raise SystemExit(f"Duplicate database inventory entry: {lab}")
        if not (ROOT / "labs" / lab / "Dockerfile").is_file():
            raise SystemExit(f"Pending database inventory references a missing Lab: {lab}")
        if not isinstance(reason, str) or not reason.strip():
            raise SystemExit(f"{lab}: pending inventory entry requires an explicit reason")
        pending_by_lab[lab] = reason

    for item in not_database_backed:
        lab = item.get("lab")
        reason = item.get("reason")
        if not isinstance(lab, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", lab):
            raise SystemExit(f"Invalid not_database_backed Lab slug: {lab!r}")
        if lab in by_lab or lab in pending_by_lab or lab in not_database_by_lab:
            raise SystemExit(f"Duplicate database inventory entry: {lab}")
        if not (ROOT / "labs" / lab / "Dockerfile").is_file():
            raise SystemExit(f"not_database_backed references a missing Lab: {lab}")
        if not isinstance(reason, str) or not reason.strip():
            raise SystemExit(f"{lab}: not_database_backed requires an explicit evidence-based reason")
        not_database_by_lab[lab] = reason

    # Every Lab with a detectable database dependency must be explicitly covered
    # or tracked as pending. This prevents new database-backed Labs from silently
    # escaping the inventory when only another Lab's files are changed.
    labs_root = ROOT / "labs"
    missing_inventory = []
    for lab_dir in sorted(path for path in labs_root.iterdir() if path.is_dir()):
        if not (lab_dir / "Dockerfile").is_file():
            continue
        lab = lab_dir.name
        if lab not in by_lab and lab not in pending_by_lab and lab not in not_database_by_lab and database_signal(lab):
            missing_inventory.append(lab)
    if missing_inventory:
        joined = ", ".join(missing_inventory)
        raise SystemExit(
            "Database-backed Labs missing from catalog/database-integrity.json: "
            f"{joined}. Add a runtime contract or an explicit legacy_pending entry for each."
        )

    print(
        f"Database integrity registry: {len(by_lab)} runtime contracts, "
        f"{len(pending_by_lab)} legacy/pending Labs, "
        f"{len(not_database_by_lab)} explicit non-database Labs."
    )
    return by_lab, pending_by_lab, not_database_by_lab


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="validate registry structure and paths")
    parser.add_argument("--lab", help="Lab slug selected by the image-build workflow")
    parser.add_argument("--container", help="running target container name or ID")
    args = parser.parse_args()

    data = load_registry()
    contracts, pending, not_database = validate_registry(data)

    if args.check:
        return 0
    if not args.lab:
        parser.error("provide --check or --lab")
    if args.lab in contracts:
        if not args.container:
            parser.error("--container is required when a runtime contract exists")
        script = ROOT / contracts[args.lab]["script"]
        print(f"Running {args.lab} database integrity contract: {script.relative_to(ROOT)}")
        subprocess.run(["bash", str(script), args.container], cwd=ROOT, check=True)
        print(f"PASS: {args.lab} database integrity contract")
        return 0
    if args.lab in pending:
        print(f"WARNING: {args.lab} is a legacy database Lab without a runtime contract: {pending[args.lab]}")
        return 0
    if args.lab in not_database:
        print(f"{args.lab}: no active database backend: {not_database[args.lab]}")
        return 0
    if database_signal(args.lab):
        raise SystemExit(
            f"{args.lab}: database use detected but no integrity contract or legacy inventory entry exists. "
            "Add a runtime contract or explicitly document the pending migration."
        )
    print(f"{args.lab}: no database contract required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
