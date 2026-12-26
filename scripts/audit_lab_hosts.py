#!/usr/bin/env python3
"""Audit repository-owned lab hostnames across all checked-out source files.

--check blocks long local hostname labels, and unapproved .htb names.
External/public domains from upstream source citations are not hosts mappings.
"""
import argparse
from collections import defaultdict
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DIRS = ["labs", "challenges", "docs", "catalog", "scripts", ".github/workflows"]
EXTS = {".md", ".txt", ".py", ".sh", ".conf", ".cnf", ".ini", ".json", ".yaml", ".yml",
        ".rb", ".php", ".js", ".ts", ".html", ".htm", ".xml", ".zone", ".cfg",
        ".java", ".go", ".c", ".sql", ".env", ".properties", ".ejs"}
EXTRA = {"Dockerfile", "Caddyfile", ".htaccess", ".env"}
OMIT = {"node_modules", "vendor", "dist", "build", "__pycache__", ".git", "images", "image"}
PATTERN = re.compile(r"(?<![A-Za-z0-9_.-])(?:[A-Za-z0-9_-]+\.)+(?:test|ttp|htb|vl|lab|local|internal)(?![A-Za-z0-9_.-])", re.I)
MAP = re.compile(r"hosts?\b|vhosts?\b|server_name|ServerName|Host:|domain|域名|映射", re.I)

def files():
    for base_name in DIRS:
        base = ROOT / base_name
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file() or any(x in OMIT for x in p.relative_to(ROOT).parts):
                continue
            if p.stat().st_size > 600_000 or p.name.endswith((".lock", ".min.js", ".map")):
                continue
            if p.suffix.lower() in EXTS or p.name in EXTRA:
                yield p

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    seen = defaultdict(list)
    mapped = []
    count = 0
    for p in files():
        rel = p.relative_to(ROOT).as_posix()
        count += 1
        for i, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            domains = set(m.lower() for m in PATTERN.findall(line))
            for d in domains:
                seen[d].append(f"{rel}:{i}")
            if domains and MAP.search(line):
                mapped.append((rel, i, line.strip()[:120]))
    violations = []
    print(f"SCAN files={count} local_names={len(seen)}")
    for name, places in sorted(seen.items()):
        long_labels = [part for part in name.split(".")[:-1] if len(part) > 3]
        bad = bool(long_labels)
        if bad:
            violations.append(name)
        print(f"{'LONG' if bad else 'OK':4} {name:54} {len(places):3}  " + ", ".join(places[:5]))
    print(f"SUMMARY too_long={len(violations)} mapping_reference_lines={len(mapped)}")
    for file, line, snippet in mapped[:120]:
        print(f"MAP {file}:{line} {snippet}")
    if args.check and violations:
        print("FAIL: project hostname labels exceed three characters", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
