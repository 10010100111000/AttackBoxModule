#!/usr/bin/env python3
import json
import re
from pathlib import Path

lab = Path(__file__).resolve().parents[1]
repo = lab.parents[1]
manifest = json.loads((lab / "flags/releases/0.1.0.json").read_text())
assert manifest["schema_version"] == 1
assert manifest["lab"] == "timing"
assert manifest["version"] == "0.1.0"

flags = manifest["flags"]
expected_flag_files = {"lfi_source", "www_data", "user", "root"}
assert set(flags) == expected_flag_files
for stage, value in flags.items():
    assert value.startswith("TTP{") and value.endswith("}"), stage
    assert (lab / "flags" / f"{stage}.txt").read_text().strip() == value, stage


def parse_quizzes(path):
    text = path.read_text(encoding="utf-8")
    blocks = re.findall(r"~~~quiz\n(.*?)\n~~~", text, flags=re.S)
    quizzes = []
    for block in blocks:
        title = re.search(r"^title:\s*(.+)$", block, flags=re.M)
        kind = re.search(r"^kind:\s*(\w+)$", block, flags=re.M)
        answer = re.search(r'^answer:\s*"([^"]+)"$', block, flags=re.M)
        assert title and kind and answer, f"Incomplete Quiz in {path}"
        assert kind.group(1) in {"flag", "question"}, (path, kind.group(1))
        quizzes.append((kind.group(1), title.group(1).strip(), answer.group(1)))
    assert quizzes, f"No Quiz blocks in {path}"
    return quizzes


def split_quizzes(path):
    quizzes = parse_quizzes(path)
    return (
        [answer for kind, _, answer in quizzes if kind == "flag"],
        [(title, answer) for kind, title, answer in quizzes if kind == "question"],
    )


web_path = repo / "challenges/timing-web/Timing Web.md"
user_path = repo / "challenges/timing-user/Timing User.md"
root_path = repo / "challenges/timing-root/Timing Root.md"

web_flags, web_questions = split_quizzes(web_path)
user_flags, user_questions = split_quizzes(user_path)
root_flags, root_questions = split_quizzes(root_path)

web_expected_flags = [flags["lfi_source"], flags["www_data"]]
user_expected_flags = web_expected_flags + [flags["user"]]
root_expected_flags = user_expected_flags + [flags["root"]]
assert web_flags == web_expected_flags, web_flags
assert user_flags == user_expected_flags, user_flags
assert root_flags == root_expected_flags, root_flags

base_questions = [
    ("图片加载接口参数名", "img"),
    ("时序识别出的普通账号", "aaron"),
    ("资料更新越权字段", "role"),
]
assert web_questions == base_questions, web_questions
assert user_questions == base_questions, user_questions
assert root_questions == base_questions, root_questions

web_body = web_path.read_text(encoding="utf-8")
assert "http://<靶机IP>/" in web_body
for challenge_path in (web_path, user_path, root_path):
    body = challenge_path.read_text(encoding="utf-8")
    if challenge_path != web_path:
        assert "http://" not in body and "访问入口" not in body, challenge_path
    flag_blocks = re.findall(r"~~~quiz\n(.*?)\n~~~", body, flags=re.S)
    for block in flag_blocks:
        if re.search(r"(?m)^kind:\s*flag\s*$", block):
            assert re.search(r"(?m)^hint:\s*\|", block), (challenge_path, block)

dockerignore = (lab / ".dockerignore").read_text(encoding="utf-8")
assert "tests" in dockerignore.splitlines(), "tests must stay out of Docker build context"

print("Timing four-Flag Manifest, Challenge progression and knowledge Quizzes are consistent.")
