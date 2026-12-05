#!/usr/bin/env python3
"""Verify CodePartTwo release manifest, image seeds and Challenge answers."""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "labs/codeparttwo/flags/releases/0.1.0.json"
NAMES = ("web", "user", "root")
CHALLENGES = {
    ROOT / "challenges/codeparttwo-web/Online Runtime.md": ("web",),
    ROOT / "challenges/codeparttwo-user/Local Account.md": ("web", "user"),
    ROOT / "challenges/codeparttwo-root/Backup Custodian.md": ("web", "user", "root"),
}

data = json.loads(MANIFEST.read_text())
flags = data.get("flags", {})
if data.get("version") != "0.1.0" or set(flags) != set(NAMES):
    raise SystemExit("Invalid CodePartTwo release manifest")
if len(set(flags.values())) != 3:
    raise SystemExit("CodePartTwo Flags are not unique")

for name in NAMES:
    value = flags[name]
    if not re.fullmatch(r"TTP\{[a-z2-7]{16}\}", value):
        raise SystemExit("Invalid " + name + " Flag format")
    seed = (ROOT / "labs/codeparttwo/flags" / (name + ".txt")).read_text().strip()
    if seed != value:
        raise SystemExit(name + " image seed differs from manifest")

for path, names in CHALLENGES.items():
    content = path.read_text()
    if not re.search(r"(?m)^lab: codeparttwo$", content):
        raise SystemExit("Wrong Lab binding: " + str(path))
    answers = re.findall(r'(?m)^answer: "([^"]+)"$', content)
    expected = [flags[name] for name in names]
    if answers != expected:
        raise SystemExit("Challenge answers differ from manifest: " + str(path))

print("CodePartTwo Flag manifest, three image seeds and staged Challenge answers are consistent")
