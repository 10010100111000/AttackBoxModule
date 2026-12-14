#!/usr/bin/env python3
import json
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
RELEASE = json.loads((LAB / "flags/releases/0.1.0.json").read_text())
FLAG_VALUES = RELEASE["flags"]

assert RELEASE["lab"] == "forgot"
assert RELEASE["version"] == "0.1.0"

for stage in ("web", "user", "root"):
    value = FLAG_VALUES[stage]
    assert value.startswith("TTP{") and value.endswith("}")
    if stage in ("user", "root"):
        assert (LAB / "flags" / f"{stage}.txt").read_text().strip() == value


def quiz_answers(path):
    content = path.read_text(encoding="utf-8")
    blocks = re.findall(r"~~~quiz\n(.*?)\n~~~", content, flags=re.S)
    answers = {}
    for block in blocks:
        title = re.search(r"^title:\s*(.+)$", block, flags=re.M)
        answer = re.search(r'^answer:\s*"([^"]+)"$', block, flags=re.M)
        assert title and answer, f"Malformed Flag quiz in {path}"
        answers[title.group(1)] = answer.group(1)
    return answers


web_answers = quiz_answers(Path("challenges/forgot-web/Helpdesk Review.md"))
root_answers = quiz_answers(Path("challenges/forgot-root/System Review.md"))

assert list(web_answers.values()) == [
    "Host",
    "访问重置链接",
    "/static",
    "Web Cache Deception",
    FLAG_VALUES["web"],
]
assert list(root_answers.values()) == [
    FLAG_VALUES["web"],
    FLAG_VALUES["user"],
    FLAG_VALUES["root"],
]


REPO = LAB.parents[1]
catalog = json.loads((REPO / "catalog/machine-research.json").read_text())
forgot = next(item for item in catalog["production_queue"]["items"] if item["id"] == "forgot")
assert forgot["status"] == "completed"
research_inventory = next(item for item in catalog["inventories"]["htb_linux"] if item["id"] == "forgot")
assert research_inventory["status"] == "completed"
assert research_inventory["existing_lab_id"] == "forgot"
root_probe = (LAB / "tests/root_probe.txt").read_text(encoding="utf-8")
assert "TTP_ROOT_FLAG_VALUE" in root_probe and "open('/root/root.txt')" in root_probe
initializer = (LAB / "app/init_db.py").read_text(encoding="utf-8")
assert 'os.urandom(32).hex()' in initializer
assert "not-known-to-player" not in initializer
# Historical research-plan files may be retired; they are not runtime Flag dependencies.

print("Forgot Flag files, release manifest, Challenge quizzes and machine catalog are consistent.")
