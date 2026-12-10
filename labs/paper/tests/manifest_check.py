#!/usr/bin/env python3
import json
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
ROOT = LAB.parents[1]
RELEASE = json.loads((LAB / "flags/releases/0.1.0.json").read_text(encoding="utf-8"))
FLAGS = RELEASE["flags"]

assert RELEASE["lab"] == "paper"
assert RELEASE["version"] == "0.1.0"

for stage in ("user", "root"):
    value = FLAGS[stage]
    assert value.startswith("TTP{") and value.endswith("}")
    inner = value[4:-1]
    assert inner and all(char.islower() or char.isdigit() or char == "_" for char in inner)
    assert (LAB / "flags" / (stage + ".txt")).read_text(encoding="utf-8").strip() == value


def quiz_answers(path):
    text = path.read_text(encoding="utf-8")
    blocks = text.split("~~~quiz")[1:]
    answers = []
    for raw_block in blocks:
        block = raw_block.split("~~~", 1)[0]
        title_line = next((line for line in block.splitlines() if line.startswith("title:")), None)
        answer_line = next((line for line in block.splitlines() if line.startswith("answer:")), None)
        assert title_line and answer_line, "Malformed Flag quiz in " + str(path)
        title = title_line.split(":", 1)[1].strip()
        answer = answer_line.split(":", 1)[1].strip().strip('"')
        assert title and answer
        answers.append((title, answer))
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
    assert not any(char.isdigit() for char in challenge.stem)

root_body = root_path.read_text(encoding="utf-8")
assert "从分配实例的公开服务开始" in root_body
assert "你已经取得" not in root_body
assert "已有普通用户账户" not in root_body

assert not (LAB / "SOURCE-LOCK.md").exists()
assert not (LAB / "writeup-challenges.json").exists()
reference = (LAB / "writeup.md").read_text(encoding="utf-8")
assert "https://0xdf.gitlab.io/2022/06/18/htb-paper.html" in reference
assert "https://pencer.io/ctf/ctf-htb-paper/" in reference
for report in ("research.md", "implementation.md", "validation.md"):
    assert (ROOT / "reports/paper" / report).is_file()
assert not (ROOT / "docs/research/HTB_PAPER_SOURCE_AUDIT.md").exists()
assert not (ROOT / "docs/research/HTB_PAPER_IMPLEMENTATION_REPORT.md").exists()

dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
assert dockerfile.rstrip().endswith('ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]')
entrypoint = (LAB / "entrypoint.sh").read_text(encoding="utf-8")
bot_env = (LAB / "bot/.env").read_text(encoding="utf-8")
workflow = (ROOT / ".github/workflows/paper-smoke.yml").read_text(encoding="utf-8")
web_smoke = (LAB / "tests/web-smoke.sh").read_text(encoding="utf-8")
user_e2e = (LAB / "tests/user-e2e.sh").read_text(encoding="utf-8")
full_e2e = (LAB / "tests/full-e2e.sh").read_text(encoding="utf-8")
web_e2e = (LAB / "tests/web-e2e.sh").read_text(encoding="utf-8")
wait_health = (LAB / "tests/wait-for-health.sh").read_text(encoding="utf-8")
entry_services = (LAB / "start-system-services.sh").read_text(encoding="utf-8")
healthcheck = (LAB / "healthcheck.sh").read_text(encoding="utf-8")
bot_package = json.loads((LAB / "bot/package.json").read_text(encoding="utf-8"))

os_password = dockerfile.split("echo 'dwight:", 1)[1].split("'", 1)[0]
bot_password_line = next(line for line in bot_env.splitlines()
                         if line.startswith("export ROCKETCHAT_PASSWORD="))
bot_password = bot_password_line.split("=", 1)[1].strip("'")
assert os_password == bot_password

assert "paperadmin" not in dockerfile.lower()
assert "paperadmin" not in entrypoint.lower()
assert "PaperAdmin!23" not in dockerfile and "PaperAdmin!23" not in entrypoint
assert "ROCKETCHAT_PASSWORD=" in web_smoke
assert "file ../hubot/.env" in web_smoke and "file ../user.txt" in web_smoke
assert "RECOVERED_CREDENTIAL_FILE" in web_smoke and "RECOVERED_CREDENTIAL_FILE" in user_e2e
assert "RECOVERED_CREDENTIAL_FILE" in full_e2e and "paperadmin$attempt" in full_e2e
assert "web-smoke.sh" in web_e2e and "user-e2e.sh" in web_e2e
assert "org.freedesktop.Accounts" not in wait_health and "docker inspect" in wait_health
assert "DWIGHT_PASSWORD" not in workflow and "RECOVERED_CREDENTIAL_FILE" in workflow
assert "Replace target with a fresh instance for Local Authority" in workflow
assert "Run Office Archive E2E from a fresh target" in workflow
assert "Run Local Authority full path E2E from a fresh target" in workflow
assert "ADMIN_USER" in (LAB / "tests/polkit-run.sh").read_text(encoding="utf-8")
root_check = (LAB / "tests/polkit-root-check.sh").read_text(encoding="utf-8")
assert "ADMIN_USER" in root_check and "sudo -S -p '' id -u" in root_check
assert bot_package["dependencies"].get("coffee-script") == "1.12.7"
assert "export PATH=\"$PWD/node_modules/.bin:$PATH\"" in entrypoint
assert "INITIAL_USER=true" in entrypoint and "INITIAL_USER=yes" not in entrypoint
assert "SystemdService=" not in dockerfile
assert "org.freedesktop.Accounts.service" in dockerfile
assert "start-system-services.sh" in dockerfile
assert "start_system_services" in entrypoint
assert "accounts-daemon" in entry_services and "polkitd" in entry_services
assert "--debug --replace" in entry_services
assert "org.freedesktop.Accounts" in healthcheck and "org.freedesktop.PolicyKit1" in healthcheck
catalog = (ROOT / "catalog/web-curriculum.json").read_text(encoding="utf-8")
assert '"e2e_ci_workflow": ".github/workflows/paper-smoke.yml"' in catalog

print("Paper Flag files, Quiz answers, standalone Challenge scope, challenge secrecy, external references, report placement and credential-reuse fixtures are consistent.")
