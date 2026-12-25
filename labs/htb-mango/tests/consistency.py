#!/usr/bin/env python3
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "flags/releases/1.0.0.json").read_text())
flags = manifest["flags"]
assert (root / "flags/user.txt").read_text().strip() == flags["user"]
assert (root / "flags/root.txt").read_text().strip() == flags["root"]

seed = (root / "database/seed.js").read_text()
assert flags["web"] in seed
assert flags["user"] not in seed and flags["root"] not in seed

# Preserve the two original records. The Web Flag is the only TTP-only field.
assert 'ObjectId("5d8e25334f3bf1432628927b")' in seed
assert 'ObjectId("5d8e25364f3bf1432628927c")' in seed
assert 'email:' not in seed
assert 'createIndex' not in seed

for flag in flags.values():
    assert flag.startswith("TTP{") and flag.endswith("}") and len(flag[4:-1]) == 16

analytics_php = (root / "app/searchbase/analytics.php").read_text()
analytics_js = (root / "app/searchbase/assets/analytics.js").read_text()
assert "cdn.flexmonster.com" not in analytics_php + analytics_js
assert "codepen.key" not in analytics_php + analytics_js
assert "codepen.io" not in analytics_php + analytics_js
assert "/assets/analytics.js" in analytics_php
assert "getContext(\"2d\")" in analytics_js
analytics = json.loads((root / "app/searchbase/data/startup-density.json").read_text())
records = analytics["records"]
assert len(records) == 50
assert set(record["YEAR"] for record in records) == {"1977", "1978", "1979", "1980", "1981", "1982"}
chart_1978 = {
    record["STATES"]: record["Startup Density"]
    for record in records
    if record["YEAR"] == "1978"
}
assert len(chart_1978) == 10
assert chart_1978["Arizona"] == 265.6
assert chart_1978["Oregon-Washington"] == 320
assert chart_1978["Washington"] == 284.8

print("Mango original user records, Flag manifest and screenshot-backed Analytics consistency passed")
