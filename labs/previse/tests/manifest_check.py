#!/usr/bin/env python3
import json
import re
from pathlib import Path

lab = Path(__file__).resolve().parents[1]
repo = lab.parents[1]
manifest = json.loads((lab / "flags/releases/0.1.0.json").read_text())
assert manifest["schema_version"] == 1
assert manifest["lab"] == "previse"
assert manifest["version"] == "0.1.0"

for stage in ("user", "root"):
    value = manifest["flags"][stage]
    assert value.startswith("TTP{") and value.endswith("}")
    assert (lab / "flags" / f"{stage}.txt").read_text().strip() == value


def quiz_answers(path):
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(r"~~~quiz\n(.*?)\n~~~", text, flags=re.S)
    answers = []
    for block in blocks:
        answer = re.search(r'^answer:\s*"([^"]+)"$', block, flags=re.M)
        assert answer, f"Missing Flag answer in {path}"
        answers.append(answer.group(1))
    return answers


web_answers = quiz_answers(repo / "challenges/previse-web/Previse Web.md")
root_answers = quiz_answers(repo / "challenges/previse-root/Previse Root.md")
assert web_answers == [manifest["flags"]["user"]]
assert root_answers == [manifest["flags"]["root"]]

mapping = json.loads((lab / "writeup-challenges.json").read_text())
assert mapping == {
    "schema_version": 1,
    "challenges": {
        "previse-web": ["user-flag"],
        "previse-root": ["root-flag"],
    },
}

print("Previse release manifest, Flag files, Challenge quizzes and writeup mapping are consistent.")
