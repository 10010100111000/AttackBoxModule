#!/usr/bin/env python3
"""Generate versioned Bookstore Flags and sync Challenge answers.

Manifest labs/sqli-union-postgres/flags/releases/<version>.json is the
single source of truth; flags/web.txt and flags/admin.txt at the lab
root are synchronized copies that the Dockerfile COPYs into the image.
Same version is idempotent: existing Manifest values are reused.
"""
from __future__ import annotations
import argparse, base64, json, re, secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/sqli-union-postgres"
CHALLENGE = ROOT / "challenges/sqli-union-postgres/书房目录检索.md"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
KEYS = ["web", "admin"]

def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode().lower().rstrip("=")
    return f"TTP{{{token}}}"

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be numeric semver, e.g. 0.1.0")
    manifest_dir = LAB / "flags/releases"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = manifest_dir / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flags = manifest.get("flags") or {}
        if manifest.get("version") != version or any(
                not isinstance(flags.get(k), str) or not FLAG_RE.fullmatch(flags[k]) for k in KEYS):
            raise SystemExit("Bookstore release manifest is invalid")
        action = "reused"
    else:
        flags = {k: new_flag() for k in KEYS}
        manifest = {"version": version, "format": "TTP{16-lowercase-base32}", "flags": flags}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"
    for k in KEYS:
        (LAB / f"flags/{k}.txt").write_text(flags[k] + "\n", encoding="utf-8")
    challenge = CHALLENGE.read_text(encoding="utf-8")
    if not re.search(r"(?m)^lab: sqli-union-postgres$", challenge):
        raise SystemExit("Challenge is not mapped to sqli-union-postgres")
    blocks = list(re.finditer(r"(?ms)^~~~quiz[ \t]*\n.*?^~~~[ \t]*$", challenge))
    flag_blocks = [m for m in blocks if re.search(r"(?m)^kind:[ \t]*flag[ \t]*$", m.group(0))]
    if len(flag_blocks) != len(KEYS):
        raise SystemExit(f"expected {len(KEYS)} Flag Quizzes, found {len(flag_blocks)}")
    # Replace from last to first so offsets stay valid; order is web, admin.
    for match, key in reversed(list(zip(flag_blocks, KEYS))):
        block, count = re.subn(r'(?m)^answer: "[^"]+"$', f'answer: "{flags[key]}"', match.group(0))
        if count != 1:
            raise SystemExit(f"expected one answer in Flag Quiz for {key}")
        challenge = challenge[:match.start()] + block + challenge[match.end():]
    CHALLENGE.write_text(challenge, encoding="utf-8")
    print(f"Bookstore release {version}: {action}; flags/web.txt, flags/admin.txt and Challenge answers synchronized")
    print("Flag values are intentionally not printed.")

if __name__ == "__main__":
    main()
