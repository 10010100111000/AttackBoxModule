#!/usr/bin/env python3
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs" / "greenhorn"
CHALLENGE = ROOT / "challenges" / "greenhorn-web" / "GreenHorn Web.md"

manifest = json.loads((LAB / "flags" / "releases" / "0.1.0.json").read_text(encoding="utf-8"))
assert manifest["lab"] == "greenhorn"
assert manifest["version"] == "0.1.0"
assert set(manifest["flags"]) == {"web"}

value = manifest["flags"]["web"]
assert re.fullmatch(r"TTP\{[a-z0-9_]+\}", value)
assert (LAB / "flags" / "web.txt").read_text(encoding="utf-8").strip() == value

challenge = CHALLENGE.read_text(encoding="utf-8")
answers = set(re.findall(r'answer:\s*"([^"]+)"', challenge))
assert value in answers, "Web Flag in Challenge does not match the versioned manifest"

for forbidden in ("SSH", "PDF", "Depix", "Root Flag", "User Flag"):
    assert forbidden not in challenge, f"Out-of-scope stage leaked into Web Challenge: {forbidden}"

print("GreenHorn Web Flag manifest and Challenge binding: PASS")
