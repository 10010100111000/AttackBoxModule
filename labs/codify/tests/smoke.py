#!/usr/bin/env python3
"""Normal-business smoke checks for the Codify target; no exploit path is exercised."""
from __future__ import annotations

import json
import os
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

import paramiko
import requests

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs/codify"
VERSION = "1.0.0"
credentials = json.loads((LAB / "credentials" / "releases" / f"{VERSION}.json").read_text())
manifest = json.loads((LAB / "flags" / "releases" / f"{VERSION}.json").read_text())

BASE_URL = os.environ.get("CODIFY_BASE_URL", "http://127.0.0.1:18080")
DIRECT_URL = os.environ.get("CODIFY_DIRECT_URL", "http://127.0.0.1:13000")
SSH_HOST = os.environ.get("CODIFY_SSH_HOST", "127.0.0.1")
SSH_PORT = int(os.environ.get("CODIFY_SSH_PORT", "10022"))
JOSHUA_PASSWORD = credentials["joshua_password"]
ROOT_PASSWORD = credentials["root_password"]
USER_FLAG = manifest["flags"]["user"]
ROOT_FLAG = manifest["flags"]["root"]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


class AnchorParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.hrefs.append(href)


def smoke_http() -> None:
    pages = {
        "/": "JavaScript Playground",
        "/about": "vm2 3.9.16",
        "/limitations": "child_process",
        "/editor": 'id="code"',
        "/examples": "Example library",
        "/support": "Help centre",
    }

    internal_links = set()
    for route, marker in pages.items():
        response = requests.get(BASE_URL + route, timeout=10)
        require(response.status_code == 200, f"{route} returned {response.status_code}")
        require(marker.lower() in response.text.lower(), f"{route} is missing expected visible content")
        parser = AnchorParser()
        parser.feed(response.text)
        for href in parser.hrefs:
            parsed = urlsplit(href)
            if href.startswith("/") and not href.startswith("//"):
                internal_links.add(parsed.path or "/")

    for route in sorted(internal_links):
        linked = requests.get(BASE_URL + route, timeout=10, allow_redirects=False)
        require(linked.status_code == 200,
                f"clickable internal link {route} returned HTTP {linked.status_code}")

    for route in pages:
        direct = requests.get(DIRECT_URL + route, timeout=10)
        require(direct.status_code == 200,
                f"direct Express route {route} returned HTTP {direct.status_code}")

    for asset in ("/style.css", "/editor.js"):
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

    timeout_response = requests.post(
        BASE_URL + "/run", json={"code": "while (true) {}"}, timeout=10
    )
    require(timeout_response.status_code == 200, "editor timeout test returned an unexpected HTTP status")
    timeout_data = timeout_response.json()
    require(
        timeout_data.get("ok") is False and "timed out" in timeout_data.get("error", "").lower(),
        "the five-second vm2 execution timeout was not enforced"
    )

    oversized = requests.post(
        BASE_URL + "/run", json={"code": "x" * 24001}, timeout=10
    )
    require(oversized.status_code == 413, "oversized editor input was not rejected")

    print("PASS: six pages, every internal link, direct Express routes, assets, editor execution, allowlist, timeout and input limits.")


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
        _stdin, stdout, _stderr = client.exec_command("id -un", timeout=10)
        username = stdout.read().decode("utf-8", "replace").strip()
        status = stdout.channel.recv_exit_status()
        require(status == 0 and username == "joshua", "OpenSSH did not authenticate the configured learner account")

        _stdin, stdout, _stderr = client.exec_command("cat /home/joshua/user.txt", timeout=10)
        user_flag = stdout.read().decode("utf-8", "replace").strip()
        status = stdout.channel.recv_exit_status()
        require(status == 0 and user_flag == USER_FLAG,
                "the User Flag did not survive the same-container restart")

        stdin, stdout, _stderr = client.exec_command("sudo -S -p '' -l", get_pty=True, timeout=15)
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

        stdin, stdout, stderr = client.exec_command(
            "su - root -c 'cat /root/root.txt'", timeout=20
        )
        stdin.write(ROOT_PASSWORD + "\n")
        stdin.flush()
        try:
            stdin.channel.shutdown_write()
        except Exception:
            pass
        root_flag = stdout.read().decode("utf-8", "replace").strip()
        root_error = stderr.read().decode("utf-8", "replace")
        status = stdout.channel.recv_exit_status()
        require(status == 0 and root_flag == ROOT_FLAG,
                "the Root Flag did not survive the same-container restart: " + root_error)
    finally:
        client.close()
    print("PASS: SSH login, sudo policy and both User/Root Flags survive container restart.")


if __name__ == "__main__":
    smoke_http()
    smoke_ssh()
