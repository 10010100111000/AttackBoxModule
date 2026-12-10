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
    assert re.fullmatch(r"TTP\\{[a-z0-9_]+\\}", value), value
    assert (LAB / "flags" / (stage + ".txt")).read_text(encoding="utf-8").strip() == value


def quiz_answers(path):
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(r"~~~quiz\\n(.*?)\\n~~~", text, flags=re.S)
    answers = []
    for block in blocks:
        title = re.search(r"^title:\\s*(.+)$", block, flags=re.M)
        answer = re.search(r'^answer:\\s*"([^"]+)"$', block, flags=re.M)
        assert title and answer, "Malformed Flag quiz in " + str(path)
        answers.append((title.group(1), answer.group(1)))
    return answers


web_path = ROOT / "challenges/paper-web/Office Archive.md"
root_path = ROOT / "challenges/paper-root/Local Authority.md"
web = quiz_answers(web_path)
root = quiz_answers(root_path)
assert len(web) == 1 and web[0][1] == FLAGS["user"]
assert len(root) == 2 and root[0][1] == FLAGS["user"] and root[1][1] == FLAGS["root"]

for challenge in (web_path, root_path):
    body = challenge.read_text(encoding="utf-8").lower()
    for forbidden in ("office.paper", "chat.office.paper", "recyclops", "queenofblad3s",
                      "static=1", "cve-2019-17671", "cve-2021-3560"):
        assert forbidden not in body, "Player-facing Challenge leaks solution detail: " + forbidden
    assert not (challenge.parent / "writeup.md").exists()

assert not (LAB / "SOURCE-LOCK.md").exists()
assert not (LAB / "writeup-challenges.json").exists()
reference = (LAB / "writeup.md").read_text(encoding="utf-8")
assert "https://0xdf.gitlab.io/2022/06/18/htb-paper.html" in reference
assert "https://pencer.io/ctf/ctf-htb-paper/" in reference
for report in ("HTB_PAPER_SOURCE_AUDIT.md", "HTB_PAPER_IMPLEMENTATION_REPORT.md"):
    assert (ROOT / "docs/research" / report).is_file()

dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
bot_env = (LAB / "bot/.env").read_text(encoding="utf-8")
workflow = (ROOT / ".github/workflows/paper-smoke.yml").read_text(encoding="utf-8")
os_password = re.search(r"echo 'dwight:([^']+)' \\| chpasswd", dockerfile)
bot_password = re.search(r"^export ROCKETCHAT_PASSWORD=(.+)$", bot_env, flags=re.M)
test_password = re.search(r"^\\s*DWIGHT_PASSWORD:\\s*(.+)$", workflow, flags=re.M)
assert os_password and bot_password and test_password
assert os_password.group(1) == bot_password.group(1) == test_password.group(1)

print("Paper Flag, Quiz, reference, report placement and credential fixtures are consistent.")
