#!/usr/bin/env python3
from __future__ import annotations
import os
import re
import secrets
import paramiko
import requests

TARGET = os.environ.get("TARGET_HOST", "soulmate")
BASE = "http://" + TARGET
SITE_HOST = "soulmate.trytopwn.test"
BEN_PASSWORD = "HouseH0ldings998"
EXPECTED_USER = os.environ["EXPECTED_USER_FLAG"]

def check(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)
    print("[PASS] " + message, flush=True)

def token_from(response: requests.Response) -> str:
    match = re.search('name="csrf_token" value="([^"]+)"', response.text)
    if not match:
        raise AssertionError("CSRF token not present in rendered form")
    return match.group(1)

def web_business_flow() -> None:
    session = requests.Session()
    headers = {"Host": SITE_HOST}
    response = session.get(BASE + "/", headers=headers, timeout=10)
    check(response.status_code == 200 and "Meet someone" in response.text, "Nginx serves the Soulmate homepage")
    username = "ci_" + secrets.token_hex(4)
    password = "CoreE2E-" + secrets.token_urlsafe(12)
    response = session.get(BASE + "/register.php", headers=headers, timeout=10)
    check(response.status_code == 200, "registration page is reachable")
    csrf = token_from(response)
    response = session.post(BASE + "/register.php", headers=headers,
        data={"csrf_token": csrf, "username": username, "name": "CI Soulmate", "password": password},
        allow_redirects=False, timeout=10)
    check(response.status_code in (302, 303), "registration creates a persisted account")
    response = session.get(BASE + "/profile.php", headers=headers, timeout=10)
    check(response.status_code == 200 and "CI Soulmate" in response.text, "authenticated profile page is rendered")
    csrf = token_from(response)
    response = session.post(BASE + "/profile.php", headers=headers,
        data={"csrf_token": csrf, "name": "CI Soulmate Updated",
              "bio": "A persistent profile from the automated acceptance test.",
              "interests": "testing, security", "phone": ""},
        allow_redirects=False, timeout=10)
    check(response.status_code in (302, 303), "profile update persists profile fields")
    response = session.get(BASE + "/", headers=headers, timeout=10)
    check("CI Soulmate Updated" in response.text, "updated profile appears on the public homepage")
    profile = session.get(BASE + "/profile.php", headers=headers, timeout=10)
    response = session.post(BASE + "/logout.php", headers=headers,
        data={"csrf_token": token_from(profile)}, allow_redirects=False, timeout=10)
    check(response.status_code in (302, 303), "logout invalidates the application session")
    response = session.get(BASE + "/login.php", headers=headers, timeout=10)
    csrf = token_from(response)
    response = session.post(BASE + "/login.php", headers=headers,
        data={"csrf_token": csrf, "username": username, "password": password},
        allow_redirects=False, timeout=10)
    check(response.status_code in (302, 303), "registered user can sign in again after logout")

def openssh_user_flow() -> None:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(TARGET, port=22, username="ben", password=BEN_PASSWORD,
        allow_agent=False, look_for_keys=False, timeout=10, banner_timeout=10, auth_timeout=10)
    stdin, stdout, stderr = ssh.exec_command("id -un && cat /home/ben/user.txt", timeout=10)
    result = stdout.read().decode("utf-8", "replace")
    error = stderr.read().decode("utf-8", "replace")
    check("ben" in result.splitlines(), "OpenSSH authenticates the intended ben account")
    check(EXPECTED_USER in result, "User Flag is readable after the ben SSH foothold")
    check(not error, "ben SSH command completed without an error")
    ssh.close()

def main() -> None:
    web_business_flow()
    openssh_user_flow()
    print("Soulmate core acceptance passed; Erlang and CrushFTP attack paths remain separate acceptance gates.", flush=True)

if __name__ == "__main__":
    main()
