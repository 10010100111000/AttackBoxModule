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
    "web": REPO / "challenges/principal-jwt-auth/AccessReview.md",
    "user": REPO / "challenges/principal-ssh-foothold/ServiceWindow.md",
    "root": REPO / "challenges/principal-ssh-ca-root/AfterHours.md",
}
if set(manifest.get("flags", {})) != set(challenge_paths):
    raise SystemExit("Release must contain Web, User and Root Flag stages")

values = []
for stage, challenge_path in challenge_paths.items():
    expected = manifest["flags"][stage]
    seed = (ROOT / "flags" / f"{stage}.txt").read_text(encoding="utf-8").strip()
    challenge = challenge_path.read_text(encoding="utf-8")
    if "http://<靶机IP>:8080/" not in challenge:
        raise SystemExit(f"{stage}: public HTTP entry is missing")
    if not re.search(r"(?m)^hint:\s*\|", challenge):
        raise SystemExit(f"{stage}: Flag Hint is missing")
    if stage in {"user", "root"} and "全新靶机" not in challenge:
        raise SystemExit(f"{stage}: Challenge must explicitly start from a clean target")
    if stage == "user" and "不依赖 Web Challenge" not in challenge:
        raise SystemExit("user: Challenge must not depend on the Web Challenge completion")
    if stage == "root" and ("不依赖 Web 或 User Challenge" not in challenge or "不要求预先拥有主机 Shell" not in challenge):
        raise SystemExit("root: Challenge must start from public HTTP without a pre-existing shell")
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

print("PASS: Web, User and Root release Flags, public entries, progressive Hints and independent starts are valid")
