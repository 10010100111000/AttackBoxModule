#!/usr/bin/env python3
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent.parent
manifest = json.loads((ROOT / "flags/releases/1.0.0.json").read_text(encoding="utf-8"))

if manifest.get("lab") != "principal" or manifest.get("version") != "1.0.0":
    raise SystemExit("Unexpected Principal release identity")

challenge_paths = {
    "web": REPO / "challenges/principal-jwt-auth/Access Review.md",
    "user": REPO / "challenges/principal-ssh-foothold/SSH Foothold.md",
    "root": REPO / "challenges/principal-ssh-ca-root/SSH CA Root.md",
}
if set(manifest.get("flags", {})) != set(challenge_paths):
    raise SystemExit("Release must contain Web, User and Root Flag stages")

values = []
for stage, challenge_path in challenge_paths.items():
    expected = manifest["flags"][stage]
    seed = (ROOT / "flags" / f"{stage}.txt").read_text(encoding="utf-8").strip()
    challenge = challenge_path.read_text(encoding="utf-8")
    answer_match = re.search(r'(?m)^answer:\s*["\']?([^"\'\s]+)', challenge)
    if not answer_match:
        raise SystemExit(f"{stage}: Challenge answer is missing")
    answer = answer_match.group(1)
    if not (seed == expected == answer):
        raise SystemExit(f"{stage}: release manifest, image seed and Challenge answer differ")
    pattern = r"TTP\{[a-z0-9_]+\}" if stage == "web" else r"TTP\{[a-z2-7]{16}\}"
    if not re.fullmatch(pattern, expected):
        raise SystemExit(f"{stage}: invalid Flag format")
    values.append(expected)

if len(values) != len(set(values)):
    raise SystemExit("Principal release Flags must be unique")

print("PASS: Web, User and Root release Flags match all image seeds and Challenge answers")
