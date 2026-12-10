#!/usr/bin/env python3
import json
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
ROOT = LAB.parents[1]
RELEASE = json.loads((LAB / "flags/releases/0.1.0.json").read_text(encoding="utf-8"))
FLAGS = RELEASE["flags"]

assert RELEASE["lab"] == "paper"
assert RELEASE["version"] == "0.1.0"

for stage in ("user", "root"):
    value = FLAGS[stage]
    assert re.fullmatch(r"TTP\{[a-z0-9_]+\}", value), value
    assert (LAB / "flags" / (stage + ".txt")).read_text(encoding="utf-8").strip() == value

def quiz_answers(path):
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(r"~~~quiz\n(.*?)\n~~~", text, flags=re.S)
    answers = []
    for block in blocks:
        title = re.search(r"^title:\s*(.+)$", block, flags=re.M)
        answer = re.search(r'^answer:\s*"([^"]+)"$', block, flags=re.M)
        assert title and answer, "Malformed Flag quiz in " + str(path)
        answers.append((title.group(1), answer.group(1)))
    return answers

web = quiz_answers(ROOT / "challenges/paper-web/Paper Web.md")
root = quiz_answers(ROOT / "challenges/paper-root/Paper Root.md")

assert len(web) == 1 and web[0][1] == FLAGS["user"]
assert len(root) == 2
assert root[0][1] == FLAGS["user"]
assert root[1][1] == FLAGS["root"]

mapping = json.loads((LAB / "writeup-challenges.json").read_text(encoding="utf-8"))
assert mapping == {
    "schema_version": 1,
    "challenges": {
        "paper-web": ["user-flag"],
        "paper-root": ["user-flag", "root-flag"]
    }
}

for challenge in (
    ROOT / "challenges/paper-web/Paper Web.md",
    ROOT / "challenges/paper-root/Paper Root.md"
):
    text = challenge.read_text(encoding="utf-8").lower()
    for forbidden in (
        "office.paper", "chat.office.paper", "recyclops", "queenofblad3s",
        "static=1", "sale/../", "cve-2019-17671", "cve-2021-3560",
        "8qozr226ahkchzdy"
    ):
        assert forbidden not in text, "Player-facing Challenge leaks solution detail: " + forbidden

dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
bot_env = (LAB / "bot/.env").read_text(encoding="utf-8")
workflow = (ROOT / ".github/workflows/paper-smoke.yml").read_text(encoding="utf-8")

os_password = re.search(r"echo 'dwight:([^']+)' \\| chpasswd", dockerfile)
bot_password = re.search(r"^export ROCKETCHAT_PASSWORD=(.+)$", bot_env, flags=re.M)
test_password = re.search(r"^\\s*DWIGHT_PASSWORD:\\s*(.+)$", workflow, flags=re.M)
assert os_password and bot_password and test_password
assert os_password.group(1) == bot_password.group(1) == test_password.group(1), "Dwight, Recyclops and CI test credentials must match"

print("Paper Flag files, release Manifest, Challenge Quiz answers, Writeup mapping and credential-reuse fixture are consistent.")
