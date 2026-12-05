#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", default="0.1.0")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    manifest_path = ROOT / "flags" / "releases" / f"{args.version}.json"
    if not manifest_path.is_file():
        raise SystemExit(f"missing fixed release manifest: {manifest_path}")
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("lab") != "pollution" or manifest.get("version") != args.version:
        raise SystemExit("manifest identity/version mismatch")

    flags = manifest.get("flags", {})
    if set(flags) != {"web", "user", "root"}:
        raise SystemExit("manifest must contain web, user and root flags")
    for stage, value in flags.items():
        if not isinstance(value, str) or not FLAG_RE.fullmatch(value):
            raise SystemExit(f"invalid {stage} flag format")
        flag_path = ROOT / "flags" / f"{stage}.txt"
        current = flag_path.read_text().strip() if flag_path.exists() else ""
        if args.check:
            if current != value:
                raise SystemExit(f"{stage} flag file differs from fixed manifest")
        else:
            flag_path.write_text(value + "\n")
            flag_path.chmod(0o600)
    print(f"Pollution Flag manifest {args.version}: {'verified' if args.check else 'synchronized'}")

if __name__ == "__main__":
    main()
