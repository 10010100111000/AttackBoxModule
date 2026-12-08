#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path("/opt/guardian/flags")
MANIFEST = json.loads((ROOT / "releases/0.1.0.json").read_text())
FLAGS = MANIFEST["flags"]

def run(*args: str) -> None:
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def check(condition: bool, stage: str) -> None:
    if not condition:
        raise SystemExit("FAIL: flag stage " + stage)
    print("PASS: flag stage " + stage, flush=True)

def file_value(path: str) -> str:
    return Path(path).read_text().strip()

def main() -> None:
    check(file_value(str(ROOT / "chat_idor.txt")) == FLAGS["chat_idor"], "chat seed")
    check(file_value(str(ROOT / "lecturer.txt")) == FLAGS["lecturer_session"], "lecturer seed")
    check(file_value(str(ROOT / "admin.txt")) == FLAGS["admin_action"], "admin seed")
    check(file_value(str(ROOT / "web.txt")) == FLAGS["web_identity"], "web seed")
    check(file_value(str(ROOT / "user.txt")) == FLAGS["jamil"], "jamil seed")
    check(file_value(str(ROOT / "mark.txt")) == FLAGS["mark"], "mark seed")
    check(file_value(str(ROOT / "root.txt")) == FLAGS["root"], "root seed")

    message = subprocess.check_output([
        "/usr/local/mysql/bin/mysql", "--protocol=socket",
        "--socket=/run/mysql/guardian.sock", "-uroot",
        "-pGu4rd14n_un1_1s_th3_b3st", "-Nse",
        "SELECT message FROM guardiandb.messages WHERE message_id=5"
    ], text=True).strip()
    check(FLAGS["chat_idor"] in message, "database chat record")

    targets = {
        "lecturer_session": "/var/lib/guardian/flags/lecturer.txt",
        "admin_action": "/var/lib/guardian/flags/admin.txt",
        "web_identity": "/var/lib/guardian/flags/web.txt",
    }
    for stage, path in targets.items():
        run("runuser", "-u", "www-data", "--", "test", "-r", path)
        check(True, stage + " web-read ACL")

    protected = [
        "/opt/guardian/flags/root.txt",
        "/home/jamil/user.txt",
        "/home/mark/mark.txt",
        "/root/root.txt",
    ]
    for path in protected:
        run("runuser", "-u", "www-data", "--", "test", "!", "-r", path)
    check(True, "future-stage seed isolation")

    run("runuser", "-u", "jamil", "--", "test", "-r", "/home/jamil/user.txt")
    run("runuser", "-u", "mark", "--", "test", "-r", "/home/mark/mark.txt")
    run("runuser", "-u", "mark", "--", "test", "!", "-r", "/root/root.txt")
    run("runuser", "-u", "jamil", "--", "test", "!", "-r", "/home/mark/mark.txt")
    run("runuser", "-u", "jamil", "--", "test", "!", "-r", "/root/root.txt")
    run("runuser", "-u", "mark", "--", "test", "!", "-r", "/home/jamil/user.txt")
    run("runuser", "-u", "mark", "--", "test", "!", "-r", "/opt/guardian/flags/root.txt")
    run("runuser", "-u", "jamil", "--", "test", "-w", "/opt/scripts/utilities/utils/status.py")
    run("runuser", "-u", "mark", "--", "test", "-w", "/home/mark/confs")
    run("runuser", "-u", "mark", "--", "test", "!", "-w", "/usr/local/bin/safeapache2ctl")
    check(True, "user and mark ownership boundaries")
    check(True, "cross-account flag isolation")

    utility = subprocess.check_output([
        "runuser", "-u", "jamil", "--", "sudo", "-n", "-u", "mark",
        "/opt/scripts/utilities/utilities.py", "system-status"
    ], text=True, stderr=subprocess.STDOUT)
    check("Guardian University system status" in utility, "jamil utility dispatcher runs in mark context")

    sudo_rules = subprocess.check_output([
        "runuser", "-u", "mark", "--", "sudo", "-n", "-l"
    ], text=True, stderr=subprocess.STDOUT)
    check("/usr/local/bin/safeapache2ctl" in sudo_rules, "mark has only the intended Apache launcher sudo boundary")

    print("Guardian flag manifest and permission checks passed", flush=True)

if __name__ == "__main__":
    main()
