#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import pathlib

import paramiko

ROOT = pathlib.Path(__file__).resolve().parents[3]
LAB = ROOT / "labs" / "twomillion"
FLAGS = json.loads((LAB / "flags/releases/1.0.0.json").read_text(encoding="utf-8"))["flags"]
HOST = os.environ.get("TWOMILLION_SSH_HOST", "127.0.0.1")
PORT = int(os.environ.get("TWOMILLION_SSH_PORT", "10022"))


def read_application_password() -> str:
    for line in (LAB / "site/.env").read_text(encoding="utf-8").splitlines():
        if line.startswith("DB_PASSWORD="):
            return line.split("=", 1)[1].strip().strip('"')
    raise RuntimeError("DB_PASSWORD is not present in the application configuration")


def main() -> None:
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(
        hostname=HOST,
        port=PORT,
        username="admin",
        password=read_application_password(),
        look_for_keys=False,
        allow_agent=False,
        timeout=20,
        banner_timeout=20,
        auth_timeout=20,
    )
    try:
        _, stdout, stderr = client.exec_command("id -un && cat /home/admin/user.txt", timeout=20)
        output = stdout.read().decode("utf-8", errors="replace")
        if "admin" not in output or FLAGS["user"] not in output:
            raise AssertionError("SSH credential reuse or User Flag check failed")
        print("[PASS] Application DB credential authenticates SSH as admin", flush=True)
        print("[PASS] SSH admin session reads the exact User Flag", flush=True)
    finally:
        client.close()


if __name__ == "__main__":
    main()
