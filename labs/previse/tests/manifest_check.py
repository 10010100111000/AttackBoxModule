#!/usr/bin/env python3
import json
from pathlib import Path

lab = Path(__file__).resolve().parents[1]
manifest = json.loads((lab / "flags/releases/0.1.0.json").read_text())
assert manifest["lab"] == "previse"
assert manifest["version"] == "0.1.0"
for stage in ("user", "root"):
    value = manifest["flags"][stage]
    assert value.startswith("TTP{") and value.endswith("}")
    assert (lab / "flags" / f"{stage}.txt").read_text().strip() == value
print("Previse Flag files and release manifest are consistent.")
