#!/usr/bin/env python3
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / "flags/releases/0.1.0.json").read_text())
flag_file = (ROOT / "flags/web.txt").read_text().strip()
challenge = (ROOT.parent.parent / "challenges/principal-jwt-auth/Access Review.md").read_text()
answer_match = re.search(r'(?m)^answer:\s*["\']?([^"\'\s]+)', challenge)
if not answer_match:
    raise SystemExit("Challenge answer is missing")
answer = answer_match.group(1)

expected = manifest["flags"]["web"]
if not (flag_file == expected == answer):
    raise SystemExit("Flag manifest, image seed and Challenge answer do not match")
if manifest.get("version") != "0.1.0" or manifest.get("lab") != "principal":
    raise SystemExit("Unexpected Principal release manifest identity")
print("PASS: versioned Flag manifest, image seed and Challenge answer are synchronized")
