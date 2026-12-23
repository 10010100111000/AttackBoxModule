#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import socket
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs" / "flink"
BASE = "http://127.0.0.1:18081"
CONTAINER = "flink-e2e"


def docker(command: str) -> str:
    result = subprocess.run(
        ["docker", "exec", CONTAINER, "bash", "-lc", command],
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    return result.stdout


def get_json(path: str) -> dict:
    with urllib.request.urlopen(BASE + path, timeout=15) as response:
        return json.load(response)


def main() -> None:
    manifest = json.loads((LAB / "flags/manifest.json").read_text(encoding="utf-8"))
    release = json.loads((LAB / "flags/releases/1.0.0.json").read_text(encoding="utf-8"))
    assert manifest == release, "Flag release manifest differs from current manifest"
    assert manifest["lab"] == "flink" and manifest["version"] == "1.0.0"

    user_flag = manifest["flags"]["user"]["value"]
    root_flag = manifest["flags"]["root"]["value"]
    assert (LAB / "flags/user.txt").read_text(encoding="utf-8").strip() == user_flag
    assert (LAB / "flags/root.txt").read_text(encoding="utf-8").strip() == root_flag

    challenge = (ROOT / "challenges/flink/Flink.md").read_text(encoding="utf-8")
    quiz_blocks = re.findall(r"~~~quiz\\s*\\n(.*?)\\n~~~", challenge, re.DOTALL)
    flag_answers = []
    question_answers = []
    for block in quiz_blocks:
        kind = re.search(r"(?m)^kind:\\s*(\\w+)\\s*$", block)
        answer = re.search(r'^answer:\\s*"([^"]+)"    assert "category: Linux Privilege Escalation" in challenge
    assert "lab: flink" in challenge
    assert re.search(r"(?m)^\s+- Sudo\s*$", challenge)

    overview = get_json("/overview")
    assert overview.get("flink-version") == "2.0.0", overview
    assert len(get_json("/taskmanagers").get("taskmanagers", [])) == 1
    assert isinstance(get_json("/jobs/overview").get("jobs"), list)
    assert isinstance(get_json("/jars").get("files"), list)

    with urllib.request.urlopen(BASE + "/", timeout=15) as response:
        dashboard = response.read().decode("utf-8", errors="replace")
    assert "Flink" in dashboard
    assert user_flag not in dashboard and root_flag not in dashboard

    with socket.create_connection(("127.0.0.1", 18022), timeout=5):
        pass

    checks = docker(
        "set -e; "
        "test \"$(id -u david)\" = 1000; "
        "test \"$(stat -c '%U:%G:%a' /home/david/flink/bin/flink)\" = 'root:root:555'; "
        "test \"$(stat -c '%U:%G:%a' /home/david/local.txt)\" = 'david:david:400'; "
        "test \"$(stat -c '%U:%G:%a' /root/proof.txt)\" = 'root:root:400'; "
        "runuser -u david -- test -r /home/david/local.txt; "
        "runuser -u david -- test ! -r /root/proof.txt; "
        "sudo -l -U david | grep -Fq 'NOPASSWD: /home/david/flink/bin/flink'; "
        "runuser -u david -- sudo -n -l >/dev/null; "
        "runuser -u david -- sudo -n /home/david/flink/bin/flink --version | grep -F 'Version: 2.0.0'; "
        "pgrep -u david -f 'StandaloneSessionClusterEntrypoint' >/dev/null; "
        "pgrep -u david -f 'TaskManagerRunner' >/dev/null"
    )
    assert checks is not None
    print("PASS: Flink 2.0.0 / Java 21, native REST, initial state, SSH, service identity, Flags and sudo policy")


if __name__ == "__main__":
    main()
, block, re.MULTILINE)
        if kind and answer and kind.group(1) == "flag":
            flag_answers.append(answer.group(1))
        elif kind and answer and kind.group(1) == "question":
            question_answers.append(answer.group(1))
    assert sorted(flag_answers) == sorted([user_flag, root_flag]), "Challenge Flag answers do not match Manifest"
    assert "2.0.0" in question_answers, "Dashboard version Question is missing or incorrect"
    assert "category: Linux Privilege Escalation" in challenge
    assert "lab: flink" in challenge
    assert re.search(r"(?m)^\s+- Sudo\s*$", challenge)

    overview = get_json("/overview")
    assert overview.get("flink-version") == "2.0.0", overview
    assert len(get_json("/taskmanagers").get("taskmanagers", [])) == 1
    assert isinstance(get_json("/jobs/overview").get("jobs"), list)
    assert isinstance(get_json("/jars").get("files"), list)

    with urllib.request.urlopen(BASE + "/", timeout=15) as response:
        dashboard = response.read().decode("utf-8", errors="replace")
    assert "Flink" in dashboard
    assert user_flag not in dashboard and root_flag not in dashboard

    with socket.create_connection(("127.0.0.1", 18022), timeout=5):
        pass

    checks = docker(
        "set -e; "
        "test \"$(id -u david)\" = 1000; "
        "test \"$(stat -c '%U:%G:%a' /home/david/flink/bin/flink)\" = 'root:root:555'; "
        "test \"$(stat -c '%U:%G:%a' /home/david/local.txt)\" = 'david:david:400'; "
        "test \"$(stat -c '%U:%G:%a' /root/proof.txt)\" = 'root:root:400'; "
        "runuser -u david -- test -r /home/david/local.txt; "
        "runuser -u david -- test ! -r /root/proof.txt; "
        "sudo -l -U david | grep -Fq 'NOPASSWD: /home/david/flink/bin/flink'; "
        "runuser -u david -- sudo -n -l >/dev/null; "
        "runuser -u david -- sudo -n /home/david/flink/bin/flink --version | grep -F 'Version: 2.0.0'; "
        "pgrep -u david -f 'StandaloneSessionClusterEntrypoint' >/dev/null; "
        "pgrep -u david -f 'TaskManagerRunner' >/dev/null"
    )
    assert checks is not None
    print("PASS: Flink 2.0.0 / Java 21, native REST, initial state, SSH, service identity, Flags and sudo policy")


if __name__ == "__main__":
    main()
