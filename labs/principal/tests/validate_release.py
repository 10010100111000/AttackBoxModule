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
    if stage == "web":
        if "http://<靶机IP>:8080/" not in challenge:
            raise SystemExit("web: direct public HTTP entry is missing")
    elif re.search(r"https?://|靶機IP|8080|TCP 22|SSH/TCP", challenge):
        raise SystemExit(f"{stage}: non-Web Challenge discloses an entry address or port")
    if not re.search(r"(?m)^hint:\s*\|", challenge):
        raise SystemExit(f"{stage}: Flag Hint is missing")
    if re.search(r"全新靶机|不依赖.*Challenge|本题从全新靶机|已有会话|预先拥有主机 Shell", challenge):
        raise SystemExit(f"{stage}: internal independence/acceptance wording leaked into player copy")
    answers = re.findall(r'(?m)^answer:\s*["\']?([^"\'\s]+)', challenge)
    expected_answers = {
        "web": [manifest["flags"]["web"]],
        "user": [manifest["flags"]["web"], manifest["flags"]["user"]],
        "root": [manifest["flags"]["web"], manifest["flags"]["user"], manifest["flags"]["root"]],
    }[stage]
    if answers != expected_answers:
        raise SystemExit(f"{stage}: Challenge must contain cumulative Flag answers in stage order")
    if not answers or not (seed == expected == answers[-1]):
        raise SystemExit(f"{stage}: release manifest, image seed and Challenge answer differ")
    pattern = r"TTP\{[a-z0-9_]+\}" if stage == "web" else r"TTP\{[a-z2-7]{16}\}"
    if not re.fullmatch(pattern, expected):
        raise SystemExit(f"{stage}: invalid Flag format")
    values.append(expected)

if len(values) != len(set(values)):
    raise SystemExit("Principal release Flags must be unique")

print("PASS: Web-only entry, cumulative Quiz Flags, Hints, Manifest and image seeds are valid")
