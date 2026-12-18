#!/usr/bin/env python3
"""Read-only Nibbles Flag, metadata, Quiz, Hint and entry contract."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FLAG_DIR = ROOT / "labs/nibbles/flags"
manifest_path = FLAG_DIR / "releases/0.1.0.json"
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
flags = manifest.get("flags", {})
flag_pattern = re.compile(r"TTP\{[a-z2-7]{16}\}")
assert manifest.get("version") == "0.1.0"
assert set(flags) == {"user", "root"}
assert flags["user"] != flags["root"]
for name, value in flags.items():
    assert isinstance(value, str) and flag_pattern.fullmatch(value), name
    assert (FLAG_DIR / f"{name}.txt").read_text(encoding="utf-8").strip() == value

question_set = [
    "/nibbleblog/",
    "4.0.3",
    "admin",
    "nibbles",
    "CVE-2015-6967",
    "My Image",
    "nibbler",
]
specs = {
    "challenges/nibbles/Nibbles.md": {
        "category": "Linux Privilege Escalation",
        "tags": ["Information Disclosure", "File Upload", "Sudo"],
        "questions": question_set + ["personal.zip", "/home/nibbler/personal/stuff/monitor.sh"],
        "flags": [flags["user"], flags["root"]],
        "web_entry": True,
    },
    "challenges/nibbles-my-image-upload/my-image-upload.md": {
        "category": "Web Security",
        "tags": ["Information Disclosure", "File Upload"],
        "questions": question_set,
        "flags": [flags["user"]],
        "web_entry": True,
    },
    "challenges/nibbles-sudo-monitor/sudo-monitor.md": {
        "category": "Linux Privilege Escalation",
        "tags": ["Information Disclosure", "File Upload", "Sudo"],
        "questions": question_set + ["personal.zip", "/home/nibbler/personal/stuff/monitor.sh"],
        "flags": [flags["user"], flags["root"]],
        "web_entry": False,
    },
}
quiz_re = re.compile(r"(?ms)^~~~quiz[ \t]*\n(.*?)^~~~[ \t]*$")

for relative, spec in specs.items():
    path = ROOT / relative
    content = path.read_text(encoding="utf-8")
    parts = content.split("---", 2)
    assert len(parts) == 3, relative
    metadata, body = parts[1], parts[2]
    assert re.search(r"(?m)^lab: nibbles$", metadata), relative
    assert re.search(rf"(?m)^category: {re.escape(spec['category'])}$", metadata), relative
    assert re.search(r"(?m)^summary: .+\S", metadata), relative
    assert re.search(r"(?m)^level: easy$", metadata), relative
    assert "默认密码" not in content, f"{relative}: guessed password must not be described as a CMS default"
    assert "成功登录 Nibbleblog 管理后台时使用的密码是什么？" in content, relative

    meta_lines = metadata.splitlines()
    tag_index = meta_lines.index("tags:")
    actual_tags = []
    for line in meta_lines[tag_index + 1:]:
        if not line.startswith("  - "):
            break
        actual_tags.append(line[4:])
    assert actual_tags == spec["tags"], (relative, actual_tags, spec["tags"])

    quiz_blocks = quiz_re.findall(content)
    question_answers = []
    flag_answers = []
    for index, block in enumerate(quiz_blocks, start=1):
        kind_match = re.search(r"(?m)^kind:[ \t]*(question|flag)[ \t]*$", block)
        assert kind_match, f"{relative}: Quiz {index} missing kind"
        assert re.search(r"(?m)^prompt:[ \t]*\|[ \t]*$", block), f"{relative}: Quiz {index} missing prompt"
        assert re.search(r"(?m)^match:[ \t]*trim[ \t]*$", block), f"{relative}: Quiz {index} missing match rule"
        answers = re.findall(r'(?m)^answer: "([^"]+)"[ \t]*$', block)
        assert len(answers) == 1, f"{relative}: Quiz {index} needs one quoted answer"
        lines = block.splitlines()
        hint_index = next((i for i, line in enumerate(lines) if line.startswith("hint:")), None)
        assert hint_index is not None, f"{relative}: Quiz {index} missing Hint"
        hint = lines[hint_index].partition(":")[2].strip()
        if hint == "|":
            hint = next((line.strip() for line in lines[hint_index + 1:] if line.startswith("  ") and line.strip()), "")
        assert hint, f"{relative}: Quiz {index} has empty Hint"
        if kind_match.group(1) == "question":
            question_answers.append(answers[0])
        else:
            flag_answers.append(answers[0])

    assert question_answers == spec["questions"], (
        f"{relative}: question order {question_answers!r} != {spec['questions']!r}"
    )
    assert flag_answers == spec["flags"], (
        f"{relative}: Flag order {flag_answers!r} != {spec['flags']!r}"
    )

    if spec["web_entry"]:
        assert "http://<靶机 IP>/" in content, relative
        assert "nibbles.trytopwn.test" in content, relative
        assert "映射到" in content and "靶机 IP" in content, relative
    else:
        assert "http://" not in content and "nibbles.trytopwn.test" not in content, relative
        assert "hosts" not in content.lower(), relative

    player_body = body.split("~~~quiz", 1)[0]
    assert not any(term in player_body for term in (
        "CVE-2015-6967", "My Image", "personal.zip", "monitor.sh",
        "/home/nibbler/personal/stuff", "sudo -l"
    )), f"{relative}: body leaks implementation details"

for value in flags.values():
    print("::add-mask::" + value)

if os.environ.get("GITHUB_OUTPUT"):
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        output.write(f"user={flags['user']}\n")
        output.write(f"root={flags['root']}\n")
        output.write("version=0.1.0\n")

print("PASS: Nibbles 0.1.0 Manifest, seeds, Challenge metadata, cumulative Quiz/Flag order, Hints and entry policy")
