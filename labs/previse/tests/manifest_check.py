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

flags = manifest["flags"]
expected_flag_files = {"http_response", "backup", "www_data", "user", "root"}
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


web_path = repo / "challenges/previse-web/Previse Web.md"
user_path = repo / "challenges/previse-user/Previse User.md"
root_path = repo / "challenges/previse-root/Previse Root.md"

web_flags, web_questions = split_quizzes(web_path)
user_flags, user_questions = split_quizzes(user_path)
root_flags, root_questions = split_quizzes(root_path)

web_expected_flags = [flags["http_response"], flags["backup"], flags["www_data"]]
user_expected_flags = web_expected_flags + [flags["user"]]
root_expected_flags = user_expected_flags + [flags["root"]]
assert web_flags == web_expected_flags, web_flags
assert user_flags == user_expected_flags, user_flags
assert root_flags == root_expected_flags, root_flags

base_questions = [
    ("HTTP response status", "302"),
    ("Redirect destination header", "Location"),
    ("Backup configuration file", "config.php"),
    ("Web service identity", "www-data"),
    ("PHP command execution function", "exec()"),
]
user_questions_expected = base_questions + [("Password hash format", "MD5Crypt")]
root_questions_expected = user_questions_expected + [("Command search environment variable", "PATH")]
assert web_questions == base_questions, web_questions
assert user_questions == user_questions_expected, user_questions
assert root_questions == root_questions_expected, root_questions

mapping = json.loads((lab / "writeup-challenges.json").read_text())
assert mapping == {
    "schema_version": 1,
    "challenges": {
        "previse-web": ["http-response", "backup-disclosure", "www-data"],
        "previse-user": ["http-response", "backup-disclosure", "www-data", "user-flag"],
        "previse-root": ["http-response", "backup-disclosure", "www-data", "user-flag", "root-flag"],
    },
}

training_password = "ilovecody112235!"
dockerignore = (lab / ".dockerignore").read_text(encoding="utf-8")
assert "tests" in dockerignore.splitlines(), "test fixtures must stay out of the target build context"
runtime_paths = [lab / "Dockerfile"]
for directory in (lab / "app", lab / "scripts", lab / "config"):
    runtime_paths.extend(path for path in directory.rglob("*") if path.is_file())
for path in runtime_paths:
    assert training_password not in path.read_text(encoding="utf-8"), (
        f"SSH training password must not be present in target runtime source: {path}"
    )

print("Previse five-Flag Manifest, Challenge progression, knowledge Quizzes and writeup mapping are consistent.")
