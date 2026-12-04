#!/usr/bin/env python3
import json
import os
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[3]
manifest = json.loads((root / "labs/strutted/flags/releases/1.0.0.json").read_text(encoding="utf-8"))
expected_user_flag = manifest["flags"]["user"]
env = os.environ.copy()
env["SSHPASS"] = "IT14d6SSP81k"
command = [
    "sshpass", "-e", "ssh",
    "-o", "StrictHostKeyChecking=no",
    "-o", "UserKnownHostsFile=/dev/null",
    "-o", "PreferredAuthentications=password",
    "-o", "PubkeyAuthentication=no",
    "-o", "LogLevel=ERROR",
    "-p", "10022",
    "james@127.0.0.1",
    "id -un && cat /home/james/user.txt",
]
result = subprocess.run(command, env=env, capture_output=True, text=True, timeout=15)
if result.returncode != 0:
    raise SystemExit("SSH password authentication failed: " + result.stderr.strip())
if result.stdout.strip().splitlines() != ["james", expected_user_flag]:
    raise SystemExit("SSH session did not return the expected james identity and User Flag")
print("Strutted OpenSSH password login and User Flag retrieval: PASS")
