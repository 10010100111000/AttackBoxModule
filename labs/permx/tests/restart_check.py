#!/usr/bin/env python3
"""External post-restart check for PermX services, seed content and SSH boundary."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

import paramiko
import requests

LAB = Path(__file__).resolve().parents[1]
FLAGS = json.loads((LAB / "flags/releases/0.1.0.json").read_text(encoding="utf-8"))["flags"]
CONFIG = (LAB / "app/chamilo/app/config/configuration.php").read_text(encoding="utf-8")
SSH_PASSWORD = re.search(r"'db_password'\s*=>\s*'([^']+)'", CONFIG).group(1)

HTTP_HOST = os.environ.get("PERMX_HTTP_HOST", "127.0.0.1")
HTTP_PORT = int(os.environ.get("PERMX_HTTP_PORT", "18080"))
SSH_PORT = int(os.environ.get("PERMX_SSH_PORT", "12222"))
BASE = f"http://{HTTP_HOST}:{HTTP_PORT}"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"[permx-restart] {message}")


session = requests.Session()
session.trust_env = False
response = session.get(BASE + "/", allow_redirects=False, timeout=20)
require(response.status_code == 302, f"default vhost after restart returned {response.status_code}")
require(response.headers.get("Location") == "http://permx.trytopwn.test/", "default redirect changed after restart")

site = session.get(BASE + "/", headers={"Host": "permx.trytopwn.test"}, timeout=20)
require(site.status_code == 200 and "PermX Training Ltd." in site.text, "static website did not persist after restart")
www = session.get(BASE + "/", headers={"Host": "www.permx.trytopwn.test"}, timeout=20)
require(www.status_code == 200 and www.text == site.text, "www vhost mismatch after restart")

lms = requests.Session()
lms.trust_env = False
lms.headers.update({"Host": "lms.permx.trytopwn.test"})
home = lms.get(BASE + "/", timeout=20)
require(home.status_code == 200 and "PermX Online Campus" in home.text, "LMS did not recover after restart")
require("Network Security Fundamentals" in home.text and "Web Application Security" in home.text, "seeded courses missing after restart")

login = lms.post(
    BASE + "/login.php",
    data={"username": "student", "password": "PermX_Student_2026!"},
    allow_redirects=True,
    timeout=20,
)
require(login.status_code == 200 and "Welcome back, Alex." in login.text and "Sign out" in login.text, "seeded student login failed after restart")

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
try:
    ssh.connect(
        HTTP_HOST,
        port=SSH_PORT,
        username="mtz",
        password=SSH_PASSWORD,
        look_for_keys=False,
        allow_agent=False,
        timeout=15,
        banner_timeout=15,
        auth_timeout=15,
    )

    def run(command: str) -> tuple[int, str, str]:
        _, stdout, stderr = ssh.exec_command(command, timeout=20)
        return stdout.channel.recv_exit_status(), stdout.read().decode("utf-8", "replace"), stderr.read().decode("utf-8", "replace")

    code, out, err = run("id -un && cat /home/mtz/user.txt")
    require(code == 0, f"mtz SSH session failed after restart: {err!r}")
    lines = [line.strip() for line in out.splitlines() if line.strip()]
    require(lines[0] == "mtz" and lines[1] == FLAGS["user"], f"persisted SSH/User Flag mismatch: {lines!r}")
    code, _, _ = run("test ! -r /root/root.txt")
    require(code == 0, "mtz can read /root/root.txt after restart")
    code, out, err = run("sudo -n -l")
    require(code == 0 and "/opt/acl.sh" in out, "mtz restricted sudo rule changed after restart")
finally:
    ssh.close()

print("PASS: PermX restarted with website, LMS seed/login, SSH mtz access and Flag boundaries intact.")
