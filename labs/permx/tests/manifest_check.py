#!/usr/bin/env python3
import json
import re
from pathlib import Path

lab = Path(__file__).resolve().parents[1]
repo = lab.parents[1]
manifest = json.loads((lab / "flags/releases/0.1.0.json").read_text(encoding="utf-8"))
assert manifest["schema_version"] == 1
assert manifest["lab"] == "permx"
assert manifest["version"] == "0.1.0"

flags = manifest["flags"]
expected_flag_keys = {"www_data", "user", "root"}
assert set(flags) == expected_flag_keys
for stage, value in flags.items():
    assert value.startswith("TTP{") and value.endswith("}"), stage
    assert (lab / "flags" / f"{stage}.txt").read_text(encoding="utf-8").strip() == value, stage
assert manifest["locations"] == {
    "www_data": "/var/www/.private/service.flag",
    "user": "/home/mtz/user.txt",
    "root": "/root/root.txt",
}


def parse_quizzes(path: Path):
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


def split_quizzes(path: Path):
    quizzes = parse_quizzes(path)
    return (
        [answer for kind, _, answer in quizzes if kind == "flag"],
        [(title, answer) for kind, title, answer in quizzes if kind == "question"],
    )


web_path = repo / "challenges/permx-web/PermX Web.md"
user_path = repo / "challenges/permx-user/PermX User.md"
root_path = repo / "challenges/permx-root/PermX Root.md"

web_flags, web_questions = split_quizzes(web_path)
user_flags, user_questions = split_quizzes(user_path)
root_flags, root_questions = split_quizzes(root_path)

web_expected_flags = [flags["www_data"]]
user_expected_flags = web_expected_flags + [flags["user"]]
root_expected_flags = user_expected_flags + [flags["root"]]
assert web_flags == web_expected_flags, web_flags
assert user_flags == user_expected_flags, user_flags
assert root_flags == root_expected_flags, root_flags

base_questions = [
    ("HTTP 临时重定向状态码", "302"),
    ("重定向目标响应头", "Location"),
    ("Chamilo 平台版本", "1.11.24"),
    ("未授权上传动作参数", "post-unsupported"),
    ("Web 处理身份", "www-data"),
]
user_questions_expected = base_questions + [
    ("Chamilo 配置文件", "configuration.php"),
    ("数据库口令配置字段", "db_password"),
    ("跨服务凭据复用", "SSH"),
]
root_questions_expected = user_questions_expected + [
    ("免密 sudo 辅助脚本", "/opt/acl.sh"),
    ("权限设置工具", "setfacl"),
    ("文件路径检查与符号链接", "符号链接"),
    ("清理任务执行间隔", "3"),
]
assert web_questions == base_questions, web_questions
assert user_questions == user_questions_expected, user_questions
assert root_questions == root_questions_expected, root_questions

web_body = web_path.read_text(encoding="utf-8")
assert "**访问入口：** `http://<靶机IP>:80/`" in web_body
for challenge_path in (web_path, user_path, root_path):
    body = challenge_path.read_text(encoding="utf-8")
    assert "trytopwn.test" not in body, challenge_path
    flag_blocks = re.findall(r"~~~quiz\n(.*?)\n~~~", body, flags=re.S)
    for block in flag_blocks:
        if re.search(r"(?m)^kind:\s*flag\s*$", block):
            assert re.search(r"(?m)^hint:\s*\|", block), (challenge_path, block)
    if challenge_path != web_path:
        assert "://" not in body and "访问入口" not in body and "<靶机IP>" not in body, challenge_path
        assert not re.search(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])", body), challenge_path

user_body = user_path.read_text(encoding="utf-8")
root_body = root_path.read_text(encoding="utf-8")
assert "全新靶机" not in user_body + root_body
assert "不依赖" not in user_body + root_body
assert "Root 权限记录" in root_body

for value in flags.values():
    for path in list((lab / "app").rglob("*")) + list((lab / "scripts").rglob("*")) + list((lab / "system").rglob("*")) + [lab / "Dockerfile"]:
        if path.is_file():
            assert value not in path.read_text(encoding="utf-8", errors="ignore"), f"Flag leaked into runtime source: {path}"

config_text = (lab / "app/chamilo/app/config/configuration.php").read_text(encoding="utf-8")
password_match = re.search(r"'db_password'\s*=>\s*'([^']+)'", config_text)
assert password_match, "Chamilo db_password is missing"
training_password = password_match.group(1)

runtime_paths = [lab / "Dockerfile"]
for directory in (lab / "app", lab / "scripts", lab / "config", lab / "system"):
    runtime_paths.extend(path for path in directory.rglob("*") if path.is_file())
for path in runtime_paths:
    if path == lab / "app/chamilo/app/config/configuration.php":
        continue
    text = path.read_text(encoding="utf-8", errors="ignore")
    assert training_password not in text, f"Reused credential leaked outside the intended config: {path}"

dockerfile = (lab / "Dockerfile").read_text(encoding="utf-8")
assert "COPY flags" not in dockerfile
assert "type=bind,source=flags/www_data.txt" in dockerfile
assert "type=bind,source=flags/user.txt" in dockerfile
assert "type=bind,source=flags/root.txt" in dockerfile
assert "$6$" in dockerfile, "mtz password must be stored as a SHA-512 crypt hash during build"

dockerignore = (lab / ".dockerignore").read_text(encoding="utf-8")
assert "tests" in dockerignore.splitlines(), "tests must stay out of the target build context"
assert "flags/releases" in dockerignore.splitlines(), "unused release manifests stay out of the build context"

acl_text = (lab / "system/acl.sh").read_text(encoding="utf-8")
assert '[ ! -f "$target" ]' in acl_text
assert '/usr/bin/sudo /usr/bin/setfacl -m u:"$user":"$perm" "$target"' in acl_text
assert '[[ "$target" != /home/mtz/* || "$target" == *..* ]]' in acl_text

reset_text = (lab / "system/reset.sh").read_text(encoding="utf-8")
for expected in ("/root/backup/passwd", "/root/backup/shadow", "/root/backup/sudoers", "/etc/cron.d/permx-cleanup"):
    assert expected in reset_text, expected

player = (lab / "tests/player_e2e.py").read_text(encoding="utf-8")
for expected in ('MODE == "web"', 'MODE == "user"', 'MODE == "root"', "PERMX_MODE", "post-unsupported"):
    assert expected in player, expected

print("PermX three-Flag Manifest, progressive Challenges, Quizzes and runtime boundaries are consistent.")
