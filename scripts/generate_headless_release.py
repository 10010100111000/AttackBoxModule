#!/usr/bin/env python3
"""Generate versioned Headless Flags and synchronize image seeds and Challenge answers."""
from __future__ import annotations
import argparse
import base64
import json
import re
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/htb-headless"
MANIFESTS = LAB / "flags/releases"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
CHALLENGES = {
    "integrated": (ROOT / "challenges/integrated/headless/Headless.md", ["user", "root"]),
    "web": (ROOT / "challenges/xss/headless/Report Review.md", ["user"]),
    "privesc": (ROOT / "challenges/linux-privilege-escalation/headless/Syscheck.md", ["root"]),
}

def new_flag() -> str:
    return "TTP{" + base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower() + "}"

def update_answers(path: Path, expected: list[str]) -> None:
    content = path.read_text(encoding="utf-8")
    matches = list(re.finditer(r'(?m)^answer: "([^"]+)"$', content))
    if len(matches) != len(expected) or "lab: htb-headless" not in content:
        raise SystemExit(f"{path}: expected {len(expected)} answers and lab: htb-headless")
    for match, flag in reversed(list(zip(matches, expected))):
        content = content[:match.start(1)] + flag + content[match.end(1):]
    path.write_text(content, encoding="utf-8")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFESTS / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags", {})
        if manifest.get("version") != version or set(flags) != {"user", "root"}:
            raise SystemExit("existing Headless release manifest is invalid")
        if any(not isinstance(flags[name], str) or not FLAG_RE.fullmatch(flags[name]) for name in ("user", "root")):
            raise SystemExit("existing Headless release contains an invalid Flag")
        if flags["user"] == flags["root"]:
            raise SystemExit("Headless User and Root Flags must be distinct")
        action = "reused"
    else:
        user, root = new_flag(), new_flag()
        while user == root:
            root = new_flag()
        flags = {"user": user, "root": root}
        manifest = {"version": version, "format": "TTP{16-lowercase-base32}", "flags": flags}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"
    (LAB / "flags/user.txt").write_text(flags["user"] + "\n", encoding="utf-8")
    (LAB / "flags/root.txt").write_text(flags["root"] + "\n", encoding="utf-8")
    for _name, (path, names) in CHALLENGES.items():
        update_answers(path, [flags[name] for name in names])
    print(f"Headless release {version}: {action}; two distinct baked Flags synchronized with three Challenges")

if __name__ == "__main__":
    main()
