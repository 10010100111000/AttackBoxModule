#!/usr/bin/env python3
"""Check Code Challenge layout, progressive Flags and player-facing disclosure."""
from __future__ import annotations
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = {
    "challenges/code/最后一份备份.md": ("Linux Privilege Escalation", ("user", "root")),
    "challenges/code-editor/一行不差.md": ("Web Security", ("user",)),
    "challenges/code-night-shift/夜班守则.md": ("Linux Privilege Escalation", ("user", "root")),
}
STAGE_TARGETS = {
    "user": ("编辑器执行环境的访问标记", "请提交在线编辑器执行环境能够读取的完整 Flag。"),
    "root": ("root 用户的访问标记", "请提交目标主机 root 用户拥有的完整 Flag。"),
}
INTERNAL_PATHS = ("/home/app-production/user.txt", "/root/root.txt")
FLAGS = json.loads((ROOT / "labs/code/flags/releases/0.1.0.json").read_text())["flags"]
BLOCK = re.compile(r"(?ms)^~~~quiz[ \\t]*\\n(.*?)^~~~[ \\t]*$")
FIELD = re.compile(r"(?m)^([a-z_]+):[ \\t]*(.*)$")

def main() -> None:
    for relative, (category, targets) in PAGES.items():
        path = pathlib.Path(relative)
        assert len(path.parts) == 3 and path.parts[0] == "challenges", relative
        raw = (ROOT / path).read_text()
        parts = raw.split("---", 2)
        assert len(parts) == 3 and parts[0] == "", (relative, "YAML frontmatter required")
        meta, body = parts[1], parts[2]
        for key in ("summary", "level", "lab", "category", "tags"):
            assert re.search(r"(?m)^" + key + r":\\s*\\S+", meta), (relative, key)
        assert re.search(r"(?m)^lab:\\s*code\\s*$", meta), relative
        assert re.search(r"(?m)^category:\\s*" + re.escape(category) + r"\\s*$", meta), relative
        assert re.search(r"(?m)^level:\\s*(easy|medium|hard)\\s*$", meta), relative
        assert not any(p in body for p in INTERNAL_PATHS), (relative, "internal Flag path leaked")
        blocks = BLOCK.findall(body)
        assert len(blocks) == len(targets), (relative, len(blocks), len(targets))
        answers = []
        for block, target in zip(blocks, targets):
            fields = {name: value for name, value in FIELD.findall(block)}
            assert set(fields) == {"title", "kind", "prompt", "answer", "hint", "match"}, (relative, fields)
            assert fields["title"] == STAGE_TARGETS[target][0], relative
            assert fields["kind"] == "flag" and fields["match"] == "trim", relative
            assert STAGE_TARGETS[target][1] in block.split("answer:")[0], relative
            answer = fields["answer"].strip('"')
            assert answer == FLAGS[target], relative
            answers.append(answer)
        tags = re.findall(r"(?m)^  - (.+)$", meta)
        assert 1 <= len(tags) <= 8 and len(set(tags)) == len(tags), (relative, tags)
        if relative.endswith("一行不差.md"):
            assert tags == ["Sandbox Escape"], (relative, tags)
            assert "http://<靶机IP>:5000/" in body, relative
        else:
            assert not re.search(r"https?://|靶机IP|:5000", body), (relative, "non-Web entry disclosed")
            for required in ("Sandbox Escape", "Password Cracking", "Credential Reuse", "SSH", "Sudo", "Path Traversal"):
                assert required in tags, (relative, required, tags)
        if relative.endswith("夜班守则.md"):
            assert answers == [FLAGS["user"], FLAGS["root"]], relative
        writeup = ROOT / path.parent / "writeup.md"
        assert writeup.is_file() and len(writeup.read_text().strip()) > 100, relative
        print("PASS: parser-compatible player content and sibling writeup:", relative)
    print("PASS: Code contract; cumulative User/Root Flags, neutral disclosure, taxonomy and hints")

if __name__ == "__main__":
    main()
