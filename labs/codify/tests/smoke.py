#!/usr/bin/env python3
"""Normal-business smoke checks for the Codify target; no exploit path is exercised."""
from __future__ import annotations

import os
from pathlib import Path

import paramiko
import requests

BASE_URL = os.environ.get("CODIFY_BASE_URL", "http://127.0.0.1:18080")
SSH_HOST = os.environ.get("CODIFY_SSH_HOST", "127.0.0.1")
SSH_PORT = int(os.environ.get("CODIFY_SSH_PORT", "10022"))
JOSHUA_PASSWORD = "spongebob1"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def smoke_http() -> None:
    pages = {
        "/": "JavaScript Playground",
        "/about": "vm2 3.9.16",
        "/limitations": "child_process",
        "/editor": 'id="code"',
    }
    for route, marker in pages.items():
        response = requests.get(BASE_URL + route, timeout=10)
        require(response.status_code == 200, f"{route} returned {response.status_code}")
        require(marker.lower() in response.text.lower(), f"{route} is missing expected visible content")

    for asset in ("/css/style.css", "/js/editor.js"):
        response = requests.get(BASE_URL + asset, timeout=10)
        require(response.status_code == 200 and len(response.content) > 100, f"static asset failed: {asset}")

    normal = requests.post(
        BASE_URL + "/run",
        json={"code": "const os = require('os'); console.log('codify-ready'); os.platform();"},
        timeout=15,
    )
    require(normal.status_code == 200, "normal editor execution returned a non-200 response")
    data = normal.json()
    require(data.get("ok") is True, "normal JavaScript execution failed")
    require("codify-ready" in data.get("stdout", ""), "console output was not returned")
    require(data.get("result") == "linux", "allowed os module did not execute")

    for module in ("fs", "child_process"):
        blocked = requests.post(BASE_URL + "/run", json={"code": f"require('{module}');"}, timeout=15)
        require(blocked.status_code == 200, f"blocked-module test returned HTTP {blocked.status_code}")
        result = blocked.json()
        require(result.get("ok") is False, f"{module} unexpectedly loaded through the normal allowlist")
        require("not allowed" in result.get("error", ""), f"{module} rejection was not explained")

    invalid = requests.post(BASE_URL + "/run", json={"code": ""}, timeout=10)
    require(invalid.status_code == 400, "empty editor input was not rejected")
    print("PASS: public pages, static assets, normal editor execution and module allowlist.")


def smoke_ssh() -> None:
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(
        SSH_HOST,
        port=SSH_PORT,
        username="joshua",
        password=JOSHUA_PASSWORD,
        timeout=12,
        auth_timeout=12,
        banner_timeout=12,
        allow_agent=False,
        look_for_keys=False,
    )
    try:
        stdin, stdout, stderr = client.exec_command("id -un", timeout=10)
        username = stdout.read().decode("utf-8", "replace").strip()
        status = stdout.channel.recv_exit_status()
        require(status == 0 and username == "joshua", "OpenSSH did not authenticate the configured learner account")

        stdin, stdout, stderr = client.exec_command("sudo -S -p '' -l", get_pty=True, timeout=15)
        stdin.write(JOSHUA_PASSWORD + "\n")
        stdin.flush()
        try:
            stdin.channel.shutdown_write()
        except Exception:
            pass
        listing = stdout.read().decode("utf-8", "replace")
        status = stdout.channel.recv_exit_status()
        require(status == 0 and "/opt/scripts/mysql-backup.sh" in listing,
                "the configured sudo command is not visible to joshua")
    finally:
        client.close()
    print("PASS: OpenSSH learner login and sudo policy enumeration.")


if __name__ == "__main__":
    smoke_http()
    smoke_ssh()
