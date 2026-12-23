#!/usr/bin/env python3
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/"flags/releases/1.0.0.json").read_text())
flags=manifest["flags"]
assert (root/"flags/user.txt").read_text().strip()==flags["user"]
assert (root/"flags/root.txt").read_text().strip()==flags["root"]
seed=(root/"database/seed.js").read_text()
assert flags["web"] in seed
assert flags["user"] not in seed and flags["root"] not in seed
for flag in flags.values():
    assert flag.startswith("TTP{") and flag.endswith("}") and len(flag[4:-1])==16
print("Mango Flag manifest consistency passed")
