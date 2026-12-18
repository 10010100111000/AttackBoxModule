#!/usr/bin/env python3
"""Generate versioned Northgate Books Flags and sync Challenge answers.

Manifest labs/sqli-union-postgres/flags/releases/<version>.json is the
single source of truth; flags/web.txt, flags/user.txt and flags/root.txt
at the lab root are synchronized copies that the Dockerfile COPYs into
the image. Same version is idempotent: existing Manifest values are
reused (a legacy "admin" key is migrated to "user", missing keys are
generated once and then reused).
"""
from __future__ import annotations
import argparse, base64, json, re, secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/sqli-union-postgres"
CHALLENGES = {
    ROOT / "challenges/sqli-union-postgres/Northgate-Books-UNION-Search.md": ["web", "user"],
    ROOT / "challenges/sqli-union-postgres-system/Northgate-Books-System.md": ["user", "root"],
}
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
KEYS = ["web", "user", "root"]

def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode().lower()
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
    flags = {}
    action = "generated"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("version") != version:
            raise SystemExit("Northgate Books release manifest is invalid")
        old = manifest.get("flags") or {}
        if "admin" in old and "user" not in old:
            old["user"] = old.pop("admin")
        flags = {k: old[k] for k in KEYS if isinstance(old.get(k), str)
                 and FLAG_RE.fullmatch(old[k])}
        action = "reused" if len(flags) == len(KEYS) else "completed"
    for k in KEYS:
        flags.setdefault(k, new_flag())
    manifest = {"version": version, "format": "TTP{16-lowercase-base32}",
                "flags": {k: flags[k] for k in KEYS}}
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    for k in KEYS:
        (LAB / f"flags/{k}.txt").write_text(flags[k] + "\n", encoding="utf-8")
    for challenge_path, keys in CHALLENGES.items():
        challenge = challenge_path.read_text(encoding="utf-8")
        if not re.search(r"(?m)^lab: sqli-union-postgres$", challenge):
            raise SystemExit(f"{challenge_path.name} is not mapped to sqli-union-postgres")
        blocks = list(re.finditer(r"(?ms)^~~~quiz[ \t]*\n.*?^~~~[ \t]*$", challenge))
        flag_blocks = [m for m in blocks if re.search(r"(?m)^kind:[ \t]*flag[ \t]*$", m.group(0))]
        if len(flag_blocks) != len(keys):
            raise SystemExit(f"expected {len(keys)} Flag Quizzes in {challenge_path.name}, found {len(flag_blocks)}")
        for match, key in reversed(list(zip(flag_blocks, keys))):
            block, count = re.subn(r'(?m)^answer: "[^"]+"$', f'answer: "{flags[key]}"', match.group(0))
            if count != 1:
                raise SystemExit(f"expected one answer in Flag Quiz for {key}")
            challenge = challenge[:match.start()] + block + challenge[match.end():]
        challenge_path.write_text(challenge, encoding="utf-8")
    print(f"Northgate Books release {version}: {action}; flags/web.txt, flags/user.txt, "
          "flags/root.txt and Challenge answers synchronized")
    print("Flag values are intentionally not printed.")

if __name__ == "__main__":
    main()
