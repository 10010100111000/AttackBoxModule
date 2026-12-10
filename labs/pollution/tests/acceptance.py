#!/usr/bin/env python3
from __future__ import annotations

import os
import secrets
import socket
import subprocess
import time

import requests

BASE = "http://collect.trytopwn.test"
FORUM = "http://forum.collect.trytopwn.test"
DEVELOPERS = "http://developers.collect.trytopwn.test"
WEB_FLAG = os.environ["EXPECTED_WEB_FLAG"]
ROLE_TOKEN = os.environ.get("EXPECTED_ROLE_TOKEN", "")
TOKEN = os.environ.get("REDIS_PASSWORD", "COLLECTR3D1SPASS")

def check(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)
    print("PASS:", message, flush=True)

def wait_http(url: str, **kwargs):
    last = None
    for _ in range(60):
        try:
            response = requests.get(url, timeout=5, **kwargs)
            return response
        except requests.RequestException as error:
            last = error
            time.sleep(2)
    raise RuntimeError(f"service did not respond: {url}: {last}")

def main() -> None:
    print("[1/6] Collect public website and account workflows", flush=True)
    home = wait_http(BASE + "/")
    check(home.status_code == 200 and "Make every integration" in home.text, "Collect homepage renders")
    about = requests.get(BASE + "/?page=about", timeout=10)
    services = requests.get(BASE + "/?page=services", timeout=10)
    contact = requests.post(BASE + "/?page=contact", data={
        "action": "contact",
        "name": "CI Acceptance",
        "email": "ci@example.test",
        "message": "Normal business workflow acceptance"
    }, timeout=10)
    check(about.status_code == 200 and "How we work" in about.text, "About page renders")
    check(services.status_code == 200 and "API Management" in services.text, "Services page renders")
    check(contact.status_code == 200 and "Your message has been recorded" in contact.text, "Contact form persists a message")

    username = "ci_" + secrets.token_hex(4)
    password = "CI-Test-Password-2026!"
    account = requests.Session()
    registered = account.post(BASE + "/?page=account", data={
        "action": "register",
        "username": username,
        "password": password,
        "display_name": "CI Tester"
    }, timeout=10)
    check(registered.status_code == 200 and "Account created" in registered.text, "Account registration succeeds")
    logged_in = account.post(BASE + "/?page=account", data={
        "action": "login",
        "username": username,
        "password": password
    }, timeout=10, allow_redirects=True)
    dashboard = account.get(BASE + "/home", timeout=10)
    if logged_in.status_code != 200 or "Welcome back" not in dashboard.text:
        print("DEBUG login status:", logged_in.status_code, "url:", logged_in.url, "history:", [r.status_code for r in logged_in.history], flush=True)
        print("DEBUG session cookie:", account.cookies.get("PHPSESSID"), flush=True)
        print("DEBUG dashboard:", dashboard.status_code, dashboard.url, dashboard.text[:900], flush=True)
    check(logged_in.status_code == 200 and "Welcome back" in dashboard.text, "Account login and dashboard work")

    print("[2/6] MyBB forum and attachment workflow", flush=True)
    forum = wait_http(FORUM + "/")
    if forum.status_code != 200 or "Collect Employee Forum" not in forum.text:
        print("DEBUG forum status:", forum.status_code, "url:", forum.url, flush=True)
        print("DEBUG forum body:", forum.text[:1200], flush=True)
    check(forum.status_code == 200 and "Collect Employee Forum" in forum.text, "MyBB forum is installed and reachable")
    register_page = requests.get(FORUM + "/member.php?action=register", timeout=10)
    check(register_page.status_code == 200 and "Register" in register_page.text, "MyBB registration page is available")
    thread_search = requests.get(FORUM + "/search.php?action=getdaily", timeout=10)
    check(thread_search.status_code in (200, 302), "MyBB search endpoint responds")

    print("[3/6] Developer portal and Redis-backed session store", flush=True)
    no_auth = requests.get(DEVELOPERS + "/health.php", timeout=10)
    check(no_auth.status_code == 401, "Developer portal enforces HTTP Basic authentication")
    developer = requests.Session()
    developer.auth = ("developers_group", "r0cket")
    health = developer.get(DEVELOPERS + "/health.php", timeout=10)
    check(health.status_code == 200 and health.text.strip() == "ok", "Developer Basic Auth credential is valid")
    login_page = developer.get(DEVELOPERS + "/login.php", timeout=10)
    check(login_page.status_code == 200 and "developer account" in login_page.text.lower(), "Developer login page renders")
    login = developer.post(DEVELOPERS + "/login.php", data={
        "username": "developer",
        "password": "DeveloperPortal2022!"
    }, timeout=10, allow_redirects=True)
    portal = developer.get(DEVELOPERS + "/index.php?page=home", timeout=10)
    check(login.status_code == 200 and "Integration overview" in portal.text, "Developer account login succeeds")
    check(WEB_FLAG in portal.text, "Developer integration record returns the fixed Web Flag")

    session_id = developer.cookies.get("PHPSESSID")
    check(bool(session_id), "Developer portal issues a PHPSESSID")
    redis = subprocess.run([
        "redis-cli", "-h", "pollution-target", "-p", "6379", "-a", TOKEN,
        "PING"
    ], text=True, capture_output=True, timeout=10)
    check(redis.returncode == 0 and "PONG" in redis.stdout, "Redis is reachable with the application credential")
    redis_key = "PHPREDIS_SESSION:" + session_id
    forged = subprocess.run([
        "redis-cli", "-h", "pollution-target", "-p", "6379", "-a", TOKEN,
        "SET", redis_key, "auth|b:1;"
    ], text=True, capture_output=True, timeout=10)
    check(forged.returncode == 0 and "OK" in forged.stdout, "Redis accepts the PHP session record")

    print("[4/6] Internal service and network boundaries", flush=True)
    for port, label in [(22, "SSH"), (80, "HTTP"), (6379, "Redis")]:
        with socket.create_connection(("pollution-target", port), timeout=5):
            print(f"PASS: {label} target port is reachable", flush=True)
    for port, label in [(3000, "Node API"), (9000, "victor FastCGI")]:
        result = subprocess.run(["nc", "-z", "-w", "2", "pollution-target", str(port)], capture_output=True)
        check(result.returncode != 0, f"{label} remains loopback-only")

    print("[5/6] Main application and MyBB attachment metadata", flush=True)
    direct_upload = requests.get(FORUM + "/uploads/proxy_history.txt", timeout=10)
    check(direct_upload.status_code in (403, 404), "Burp history is not directly exposed outside MyBB permissions")
    attachment = requests.get(FORUM + "/attachment.php?aid=1", timeout=10)
    check(attachment.status_code in (200, 403), "Seeded MyBB attachment endpoint responds")
    check("login" in attachment.text.lower() or "permission" in attachment.text.lower() or attachment.status_code in (302, 403),
          "Guest access to the seeded attachment is restricted")

    print("[6/6] Smoke acceptance complete", flush=True)
    print("Pollution normal-business and service acceptance: PASS", flush=True)

if __name__ == "__main__":
    main()
