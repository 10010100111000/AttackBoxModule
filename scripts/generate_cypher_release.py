#!/usr/bin/env python3
"""Create/reuse immutable Cypher release Flags and sync target seeds + Quiz answers."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/cypher"
FLAGS_DIR = LAB / "flags"
MANIFEST_DIR = FLAGS_DIR / "releases"
DEFAULT_FLAGS = {
    "web": "TTP{l0g1n_byp4ss_w0rk5}",
    "user": "TTP{h1st0ry_h4s_s3cr3ts}",
    "root": "TTP{b0t5_c4n_b3_r00t}",
}
FLAG_RE = re.compile(r"^TTP\{[a-z0-9_]{8,48}\}$")
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
CHALLENGES = (
    (ROOT / "challenges/cypher-web/Workspace Overview.md", ("web",)),
    (ROOT / "challenges/cypher-user/Graph ASM Operator.md", ("web", "user")),
    (ROOT / "challenges/cypher-root/Graph ASM Administrator.md", ("web", "user", "root")),
    (ROOT / "challenges/cypher-complete/Cypher.md", ("web", "user", "root")),
)


def sync_challenge(path: Path, names: tuple[str, ...], values: dict[str, str], check: bool) -> None:
    content = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: cypher$", content):
        raise SystemExit(f"{path.relative_to(ROOT)} is missing lab: cypher")
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != len(names):
        raise SystemExit(
            f"{path.relative_to(ROOT)}: expected {len(names)} Quiz answers, found {len(matches)}"
        )
    updated = content
    for match, name in reversed(list(zip(matches, names))):
        expected = values[name]
        if check and match.group(1) != expected:
            raise SystemExit(f"{path.relative_to(ROOT)} has an out-of-sync {name} answer")
        updated = updated[:match.start(1)] + expected + updated[match.end(1):]
    if not check and updated != content:
        path.write_text(updated, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not VERSION_RE.fullmatch(args.version):
        raise SystemExit("version must be semantic x.y.z")

    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{args.version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        values = manifest.get("flags", {})
        if manifest.get("lab") != "cypher" or manifest.get("version") != args.version:
            raise SystemExit("Cypher release manifest Lab/version mismatch")
        if set(values) != set(DEFAULT_FLAGS):
            raise SystemExit("Cypher manifest must contain exactly web, user and root")
        if any(not isinstance(values[name], str) or not FLAG_RE.fullmatch(values[name]) for name in DEFAULT_FLAGS):
            raise SystemExit("Cypher manifest contains an invalid TTP L33t Flag")
        if len(set(values.values())) != 3:
            raise SystemExit("Cypher release Flags must be distinct")
    else:
        if args.check:
            raise SystemExit(f"missing release manifest: {manifest_path.relative_to(ROOT)}")
        values = dict(DEFAULT_FLAGS)
        manifest = {
            "lab": "cypher",
            "version": args.version,
            "format": "TTP{short-l33t-phrase}",
            "flags": values,
            "locations": {
                "web": "authenticated Graph ASM Dashboard / Workspace reference",
                "user": "/home/graphasm/user.txt",
                "root": "/root/root.txt",
            },
            "stages": [
                "web_dashboard_after_cypher_login_injection",
                "graphasm_user_after_neo4j_command_execution_and_credential_reuse",
                "root_after_sudo_bbot_module_loading",
            ],
        }
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    for name, value in values.items():
        seed_path = FLAGS_DIR / f"{name}.txt"
        expected = value + "\n"
        if args.check:
            if not seed_path.exists() or seed_path.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"target seed is out of sync: {seed_path.relative_to(ROOT)}")
        else:
            seed_path.write_text(expected, encoding="utf-8")

    for path, names in CHALLENGES:
        if not path.is_file():
            raise SystemExit(f"missing Challenge document: {path.relative_to(ROOT)}")
        sync_challenge(path, names, values, args.check)

    print(f"Cypher {args.version}: {'verified' if args.check else 'synchronized'} three immutable TTP L33t Flags.")
    print("Flag values are intentionally not printed.")


if __name__ == "__main__":
    main()
