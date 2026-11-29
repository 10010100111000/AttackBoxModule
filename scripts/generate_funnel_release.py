#!/usr/bin/env python3
"""Generate a versioned Funnel database Flag and synchronize the image seed and Challenge."""
from __future__ import annotations
import argparse, base64, json, re, secrets
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "labs/funnel"
MANIFEST_DIR = LAB / "flags/releases"
CHALLENGE = ROOT / "challenges/startpoint/funnel/Funnel.md"
VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[a-z0-9]+(?:[.-][a-z0-9]+)*)?$")
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
def new_flag() -> str:
    token = base64.b32encode(secrets.token_bytes(10)).decode("ascii").rstrip("=").lower()
    return f"TTP{{{token}}}"
def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    version = parser.parse_args().version
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("version must be semantic version, e.g. 0.1.0")
    MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    manifest_path = MANIFEST_DIR / f"{version}.json"
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        flag = manifest.get("flag")
        if manifest.get("version") != version or not isinstance(flag, str) or not FLAG_RE.fullmatch(flag):
            raise SystemExit("existing Funnel release manifest is invalid")
        action = "reused"
    else:
        flag = new_flag()
        manifest = {"version": version, "format": "TTP{16-lowercase-base32}", "flag": flag,
                    "location": "PostgreSQL secrets.public.flag.value"}
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        action = "generated"
    (LAB / "flags/flag.txt").write_text(flag + "\n", encoding="utf-8")
    content = CHALLENGE.read_text(encoding="utf-8")
    matches = list(re.finditer(r'(?m)^answer: "[^"]+"$', content))
    if len(matches) != 1 or not re.search(r"(?m)^lab: funnel$", content):
        raise SystemExit("Funnel Challenge must contain exactly one answer and lab: funnel")
    content = content[:matches[0].start()] + f'answer: "{flag}"' + content[matches[0].end():]
    CHALLENGE.write_text(content, encoding="utf-8")
    print(f"Funnel release {version}: {action}; PostgreSQL seed and Challenge answer synchronized")
if __name__ == "__main__":
    main()
