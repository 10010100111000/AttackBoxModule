#!/usr/bin/env python3
from __future__ import annotations

import json
import os
from pathlib import Path

import paramiko

ROOT = Path(__file__).resolve().parents[3]
BASE_CONFIG = ROOT / "labs/linkvortex/config/ghost-runtime.production.json"
SSH_HOST = "127.0.0.1"
SSH_PORT = int(os.environ.get("LINKVORTEX_SSH_PORT", "12222"))


def run(client: paramiko.SSHClient, command: str) -> tuple[str, str, int]:
    _stdin, stdout, stderr = client.exec_command(command, timeout=20)
    output = stdout.read().decode("utf-8", errors="replace")
    error = stderr.read().decode("utf-8", errors="replace")
    return output, error, stdout.channel.recv_exit_status()


def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)
    print("PASS: " + message, flush=True)


def main() -> None:
    expected_user = os.environ["LINKVORTEX_EXPECTED_USER"].strip()
    config = json.loads(BASE_CONFIG.read_text(encoding="utf-8"))
    password = config["mail"]["options"]["auth"]["pass"]
    check(config["mail"]["options"]["auth"]["user"] == "bob@linkvortex.ttp", "the runtime configuration preserves the original SMTP identity")

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(
        SSH_HOST,
        port=SSH_PORT,
        username="bob",
        password=password,
        allow_agent=False,
        look_for_keys=False,
        timeout=20,
        auth_timeout=20,
    )

    user_flag, _error, status = run(client, "cat /home/bob/user.txt")
    check(status == 0 and user_flag.strip() == expected_user, "the recovered SMTP credential authenticates to Bob SSH and reads the exact User Flag")

    sudo_list, _error, status = run(client, "sudo -n -l")
    check(status == 0 and "/opt/ghost/clean_symlink.sh" in sudo_list and "*.png" in sudo_list, "Bob receives only the intended cleanup-script sudo rule")

    smoke, _error, status = run(
        client,
        "printf 'linkvortex-cleanup-smoke\\n' > /home/bob/.cache/safe-target.txt && "
        "ln -sfn /home/bob/.cache/safe-target.txt /home/bob/.cache/target-link && "
        "ln -sfn /home/bob/.cache/target-link /home/bob/.cache/smoke.png && "
        "CHECK_CONTENT=true sudo -n /usr/bin/bash /opt/ghost/clean_symlink.sh /home/bob/.cache/smoke.png",
    )
    check(status == 0 and "linkvortex-cleanup-smoke" in smoke, "the original cleanup script moves and reads a harmless Bob-owned symbolic link")

    run(client, "rm -f /home/bob/.cache/safe-target.txt /home/bob/.cache/target-link")
    client.close()
    print("LINKVORTEX BOB SSH AND CLEANUP BOUNDARY ACCEPTANCE PASSED", flush=True)


if __name__ == "__main__":
    main()
