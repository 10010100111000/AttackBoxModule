#!/usr/bin/env python3
"""One-time, deterministic migration of player-controlled lab hostnames to .ttp.

Run --apply on the checkout and commit all changed files together. This script
uses explicit lab base domains; upstream citations, external APIs, package
namespaces and generic negative-host fixtures are not rewritten.
"""
import argparse
from collections import Counter
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
AREAS = ("labs", "challenges", "docs", "catalog", "scripts")
SUFFIXES = {".md", ".txt", ".py", ".sh", ".conf", ".cnf", ".ini",
            ".json", ".yaml", ".yml", ".rb", ".php", ".js", ".ts", ".html",
            ".htm", ".xml", ".zone", ".cfg", ".java", ".go", ".c",
            ".sql", ".env", ".properties", ".ejs", ".css", ".jinja", ".vue"}
NAMES = {"Dockerfile", "Caddyfile", ".htaccess", ".env", "Makefile"}
SKIP_PARTS = {"node_modules", "vendor", "dist", "build", "__pycache__", ".git",
              "site-packages", "third_party", "third-party"}
# Only known lab-owned second-level domains, not external names or
# example.test placeholders. Original writeup references are excluded below.
BASES = set("""
2million alert altered armaxis artificial boardlight bountyhunter broscience
cat cctv collect conversor cozyhosting cronos crossfit delivery devvortex
django dog editorial environment era expressway facts finops forge forgot friendzone friendzoneportal
funnel gavel goodgames graph greenhorn guardian hacknet heal health horizontall
ironpulse ledger linkvortex mailroom metapress metatwo nibbles nocturnal
oouch openadmin outbound panda pandora photobomb pilgrimage pollution
postman previous previse race reset shared shoppy soccer soulmate stocker
strutted superpass timing titanic topology trick underpass usage validation
variatype yummy
""".split())
OVERRIDES = {
    # The original long labels only serve as named VHosts, not a fixed binary protocol.
    "internal-administration.goodgames.trytopwn.test": "adm.goodgames.ttp",
    "offramp.expressway.trytopwn.test": "off.expressway.ttp",
    "soc-player.soccer.trytopwn.test": "soc.soccer.ttp",
    "development-test.trytopwn.test": "dev.ironpulse.ttp",
    "preprod-payroll.trick.test": "pay.trick.ttp",
    "preprod-marketing.trick.test": "mkt.trick.ttp",
    "edge-eu-free-1.2million.trytopwn.test": "cdn.2million.ttp",
    "staff-review-panel.mailroom.htb": "rev.mailroom.ttp",
    "staff-review-panel.mailroom.ttp": "rev.mailroom.ttp",
    # This label is for the internal second-stage portal; keep its distinct Host.
    "developers.collect.trytopwn.test": "dev.collect.ttp",
    "internal-api.graph.trytopwn.test": "api.graph.ttp",
    "internal-api.graph.ttp": "api.graph.ttp",
}
# Absolute DNS FQDNs can end in a dot; retain the whole hostname while
# allowing a trailing dot in zone records, logs and prose.
# Domain strings are bounded so fragments of URLs, paths, emails or other names
# are not accidentally replaced. The entire DNS name is matched.
HOST = re.compile(
    r"(?<![A-Za-z0-9_.-])(?:[A-Za-z0-9_-]+\.)+"
    r"(?:test|ttp|htb|vl|local|internal|red)(?![A-Za-z0-9_-])",
    re.I,
)
TEST_DOMAINS = {"example.test", "unconfigured.example.test", "normal.example.test",
                "review.example.test", "updated.example.test",
                "updated-review.example.test", "reports.example.test",
                "player.example.test", "poison.test"}
SKIP_FILES = {"scripts/migrate_lab_domains.py", "scripts/audit_lab_hosts.py"}
# Upstream provenance must retain original target names, URLs and hashes.
SKIP_BASENAMES = {"source-lock.json", "SOURCE-LOCK.json",
                  "SOURCE-LOCK.md", "LICENSE-NOTICES.md"}

def convert(name):
    original = name.lower()
    if original in TEST_DOMAINS or original == "org.strutted.htb":
        return name
    if original in OVERRIDES:
        return OVERRIDES[original]
    labels = original.split(".")
    if original.endswith(".trytopwn.test"):
        # e.g. portal.guardian.trytopwn.test => portal.guardian.ttp
        new = original[:-len(".trytopwn.test")] + ".ttp"
    elif original == "trytopwn.test":
        new = "ttp"
    elif labels[-1] in {"test", "htb", "vl", "local", "red"} and labels[-2] in BASES:
        new = ".".join(labels[:-1] + ["ttp"])
    else:
        return name
    if new == "ttp":
        return new
    levels = new.split(".")
    if len(levels) > 3:
        raise ValueError(f"four-level domain needs an explicit mapping: {name} -> {new}")
    return new

def sources():
    for area in AREAS:
        base = ROOT / area
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(ROOT)
            if rel.as_posix() in SKIP_FILES or path.name in SKIP_BASENAMES:
                continue
            if any(part in SKIP_PARTS for part in rel.parts):
                continue
            if path.stat().st_size > 500_000 or path.name.endswith((".min.js", ".lock", ".map")):
                continue
            if path.suffix.lower() in SUFFIXES or path.name in NAMES:
                yield path

def migrate(content, path):
    rel = path.relative_to(ROOT).as_posix()
    # The zone's left-hand names are relative records, and need adjustment
    # together with their FQDN and corresponding tests.
    if rel == "labs/trick/config/trick.test.zone":
        content = content.replace("preprod-payroll", "pay").replace("preprod-marketing", "mkt")
    def sub(m):
        return convert(m.group(0))
    result = HOST.sub(sub, content)
    # Cookie Domain attributes commonly start with a leading dot, unlike
    # plain hostnames; rewrite those as well or cross-subdomain cart/login
    # flows silently lose their cookies after a domain migration.
    result = re.sub(
        r"(?<![A-Za-z0-9_-])\.([A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*)\.trytopwn\.test\b",
        lambda match: "." + match.group(1) + ".ttp", result, flags=re.I,
    )
    # Original DNS zone filename isn't a player-visible domain but migrate it
    # consistently with Docker COPY and BIND setup configuration.
    if "trick.test.zone" in result:
        result = result.replace("trick.test.zone", "trick.ttp.zone")
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    changes = []
    occurrences = Counter()
    count = 0
    for path in sources():
        count += 1
        raw = path.read_bytes()
        if b"\0" in raw:
            continue
        try:
            before = raw.decode("utf-8")
        except UnicodeError:
            continue
        after = migrate(before, path)
        if before == after:
            continue
        diff = len(before) - len(after)
        changes.append((path, after, diff))
        occurrences[path.parts[len(ROOT.parts)]] += 1
    print(f"Scanned {count} text sources; {len(changes)} files need migration.", flush=True)
    for area, total in sorted(occurrences.items()):
        print(f"  {area}: {total} files")
    for path, _, delta in changes:
        print(f"  CHANGE {path.relative_to(ROOT).as_posix()} (character delta {delta})")
    if args.check:
        if changes:
            print("FAIL: legacy lab host references remain. Run migration --apply.", file=sys.stderr)
            return 1
        # Additionally enforce <=3 labels for all .ttp names, even ones not
        # touched by this migration. Never apply the rule to public URL hosts.
        bad = []
        for path in sources():
            for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                for m in HOST.findall(line):
                    if m.lower().endswith(".ttp") and len(m.split(".")) > 3:
                        bad.append(f"{path.relative_to(ROOT)}:{number} {m}")
        if bad:
            print("FAIL: four-level .ttp hostnames:\n" + "\n".join(bad[:50]), file=sys.stderr)
            return 1
        print("PASS: hostname migration and .ttp hierarchy checks")
        return 0
    if args.apply:
        for path, new, _ in changes:
            path.write_text(new, encoding="utf-8")
        zone = ROOT / "labs/trick/config/trick.test.zone"
        renamed = ROOT / "labs/trick/config/trick.ttp.zone"
        if zone.exists():
            zone.rename(renamed)
            print(f"  RENAME {zone.relative_to(ROOT)} => {renamed.relative_to(ROOT)}")
        print("Applied changes. Review diff and run --check before committing.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
