#!/usr/bin/env python3
"""Static contract for Previous Challenge text, taxonomy, entry and Flag mapping."""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[3]
LAB = ROOT / "labs/previous"
manifest = json.loads((LAB / "flags/releases/0.1.0.json").read_text(encoding="utf-8"))
flags = manifest["flags"]
assert manifest["version"] == "0.1.0"
assert set(flags) == {"web", "file", "user", "root"}
assert len(set(flags.values())) == 4
for stage, filename in {
    "web": "web.txt", "file": "flag2.txt", "user": "user.txt", "root": "root.txt"
}.items():
    assert (LAB / "flags" / filename).read_text().strip() == flags[stage]

specs = {
    "challenges/previous-integrated/Previous.md": (
        "Linux Privilege Escalation",
        ["Next.js", "Authentication Bypass", "Path Traversal", "File Read",
         "Credential Recovery", "SSH", "Sudo", "Terraform", "Symlink"],
        ["web", "file", "user", "root"], False,
    ),
    "challenges/previous-docs-access/Docs.md": (
        "Web Security", ["Next.js", "Authentication Bypass"], ["web"], True,
    ),
    "challenges/previous-file-read/Download.md": (
        "Web Security", ["Next.js", "Authentication Bypass", "Path Traversal", "File Read"],
        ["web", "file"], True,
    ),
    "challenges/previous-linux-foothold/SSH.md": (
        "Linux Fundamentals",
        ["Next.js", "Authentication Bypass", "Path Traversal", "File Read",
         "Credential Recovery", "SSH"],
        ["web", "file", "user"], False,
    ),
    "challenges/previous-linux-root/Terraform.md": (
        "Linux Privilege Escalation",
        ["Next.js", "Authentication Bypass", "Path Traversal", "File Read",
         "Credential Recovery", "SSH", "Sudo", "Terraform", "Symlink"],
        ["web", "file", "user", "root"], False,
    ),
}
for relative, (category, tags, stages, web_entry) in specs.items():
    path = ROOT / relative
    body = path.read_text(encoding="utf-8")
    front = re.match(r"(?s)^---\\s*\\n(.*?)\\n---\\s*\\n", body)
    assert front, relative
    meta = front.group(1)
    assert re.search(r"(?m)^lab: previous$", meta), relative
    assert re.search(r"(?m)^category:\\s*" + re.escape(category) + r"\\s*$", meta), relative
    actual_tags = re.findall(r"(?m)^  - (.+)$", meta)
    assert actual_tags == tags, (relative, actual_tags)
    answers = re.findall(r'(?m)^answer: "([^"]+)"$', body)
    expected_answers = [flags[stage] for stage in stages]
    assert answers == expected_answers, (relative, answers)
    blocks = re.findall(r"(?ms)^~~~quiz\\s*\\n(.*?)^~~~\\s*$", body)
    assert len(blocks) == len(stages), relative
    for number, block in enumerate(blocks, 1):
        assert re.search(r"(?m)^kind:\\s*flag\\s*$", block), (relative, number)
        assert re.search(r"(?m)^hint:\\s*\\|", block), (relative, number)
    if web_entry:
        assert "**访问入口：** http://<靶机 IP>:80/" in body, relative
    else:
        assert "**访问入口：**" not in body and "http://" not in body, relative
    assert "不依赖" not in body and "从全新靶机开始" not in body, relative

print("PASS: Previous Manifest, four Flag seeds, five Challenge stages, taxonomy, IP-first Web entries, non-Web entry policy and Quiz/Hint contracts")
