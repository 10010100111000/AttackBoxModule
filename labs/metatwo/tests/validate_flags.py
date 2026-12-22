#!/usr/bin/env python3
"""Check the release Manifest, baked flag files and player Quiz answers agree."""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[3]
manifest_path = root / "labs/metatwo/flags/releases/0.1.0.json"
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
challenge = (root / "challenges/metatwo/MetaTwo.md").read_text(encoding="utf-8")

expected = manifest["flags"]
if set(expected) != {"user", "root"}:
    raise SystemExit("FAIL: MetaTwo manifest must define user and root objectives")

for key, relative in (
    ("user", "labs/metatwo/flags/user.txt"),
    ("root", "labs/metatwo/flags/root.txt"),
):
    actual = (root / relative).read_text(encoding="utf-8").strip()
    if actual != expected[key]:
        raise SystemExit("FAIL: baked flag file differs from Manifest: " + key)
    if not re.fullmatch(r"TTP\{[a-z2-7]{16}\}", actual):
        raise SystemExit("FAIL: invalid flag format: " + key)

blocks = re.findall(r"~~~quiz\s*(.*?)\s*~~~", challenge, flags=re.DOTALL)
answers = []
for block in blocks:
    if re.search(r"(?m)^kind:\s*flag\s*$", block):
        match = re.search(r'(?m)^answer:\s*"([^"]+)"\s*$', block)
        if not match:
            raise SystemExit("FAIL: Flag Quiz has no quoted answer")
        answers.append(match.group(1))

if len(answers) != 2 or set(answers) != set(expected.values()):
    raise SystemExit("FAIL: Challenge Flag Quiz answers do not match Manifest")
print("PASS: MetaTwo Flag Manifest, image files and Challenge answers agree")
