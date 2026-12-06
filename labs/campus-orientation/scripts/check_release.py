#!/usr/bin/env python3
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
LAB=ROOT/"labs/campus-orientation"
manifest=json.loads((LAB/"flags/releases/0.2.0.json").read_text())
assert manifest.get("version")=="0.2.0"
flags=manifest.get("flags",{})
assert list(flags)==["default_credentials"]
values=list(flags.values())
assert len(set(values))==len(values)
assert all(re.fullmatch(r"TTP\{[a-z2-7]{16}\}",value) for value in values)

challenge=ROOT/"challenges/campus-orientation-default-credentials/新生初始凭据.md"
body=challenge.read_text()
answers=re.findall(r'(?m)^answer: "([^"]+)"$',body)
assert answers==[flags["default_credentials"]], "Challenge answer must match the immutable release manifest"

seed=(LAB/"src/db.js").read_text()
assert seed.count(flags["default_credentials"])==1, "the fixed Flag must be seeded into exactly one student's normal message record"
assert "20261234567892" in seed and "'567892','active'" in seed
print("Campus Orientation 0.2.0: Flag manifest, Challenge answer and seeded business record verified.")
