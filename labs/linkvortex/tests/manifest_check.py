#!/usr/bin/env python3
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "flags/releases/0.1.0.json").read_text())
pattern = re.compile(r"^TTP\{[a-z2-7]{16}\}$")
for name in ("user", "root"):
    expected = manifest["flags"][name]
    actual = (root / f"flags/{name}.txt").read_text().strip()
    if not pattern.fullmatch(expected) or actual != expected:
        raise SystemExit(f"FAIL: {name} Flag differs from the release Manifest")
print("PASS: LinkVortex Flag files match release Manifest 0.1.0")
