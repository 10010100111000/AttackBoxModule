#!/usr/bin/env python3
"""Verify Delivery's persisted ticket, verified Mattermost account and SSH user."""
from __future__ import annotations

import json
import os
from pathlib import Path

import paramiko
import requests
from bs4 import BeautifulSoup

HELPDESK = os.environ.get("DELIVERY_HELPDESK_URL", "http://helpdesk.delivery.trytopwn.test")
MATTERMOST = os.environ.get("DELIVERY_MATTERMOST_URL", "http://delivery.trytopwn.test:8065")
SSH_PORT = int(os.environ.get("DELIVERY_SSH_PORT", "2222"))
MM_PASSWORD = "E2E-Player-Password-2026!"
SSH_USER_PASSWORD = "Youve_G0t_Mail!"
MANIFEST = Path(os.environ.get("DELIVERY_RELEASE_MANIFEST", "labs/delivery/flags/releases/0.1.0.json"))
STATE = Path(os.environ.get("DELIVERY_E2E_STATE", "/tmp/delivery-e2e-state.json"))


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def parse_hidden(form):
    return {field["name"]: field.get("value", "") for field in form.select('input[type="hidden"][name]')}


def verify_ticket(state):
    session = requests.Session()
    response = session.get(HELPDESK + "/login.php", timeout=15)
    soup = BeautifulSoup(response.text, "html.parser")
    form = soup.select_one("form#clientLogin")
    require(form is not None, "osTicket status form missing after restart")
    data = parse_hidden(form)
    data.update({"lemail": state["ticket_email"], "lticket": state["ticket_number"]})
    response = session.post(HELPDESK + "/login.php", data=data, allow_redirects=True, timeout=20)
    require(response.ok, "ticket status login failed after restart")
    page = session.get(HELPDESK + "/tickets.php", timeout=15)
    require(page.ok, "ticket list unavailable after restart")
    require("Delivery E2E support request" in page.text, "created ticket did not persist across restart")
    detail_links = [a.get("href", "") for a in BeautifulSoup(page.text, "html.parser").select("a[href]")
                    if "tickets.php?id=" in a.get("href", "")]
    require(detail_links, "persisted ticket detail link missing after restart")
    detail = session.get(requests.compat.urljoin(HELPDESK + "/", detail_links[0]), timeout=15)
    require(detail.ok and "do_verify_email" in detail.text,
            "Mattermost verification email did not persist in the osTicket thread")


def verify_mattermost(expected_flag, username):
    response = requests.post(MATTERMOST + "/api/v4/users/login", json={
        "login_id": username,
        "password": MM_PASSWORD,
    }, timeout=20)
    require(response.ok, "verified Mattermost account did not persist or authenticate after restart")
    token = response.headers.get("Token")
    require(token, "Mattermost login returned no token after restart")
    headers = {"Authorization": "Bearer " + token}
    team = requests.get(MATTERMOST + "/api/v4/teams/name/delivery", headers=headers, timeout=20)
    require(team.ok, "Delivery team unavailable after restart")
    channels = requests.get(MATTERMOST + "/api/v4/teams/%s/channels" % team.json()["id"],
                            headers=headers, timeout=20)
    require(channels.ok, "Mattermost channels unavailable after restart")
    channel = next((item for item in channels.json() if item.get("name") == "internal"), None)
    require(channel is not None, "Internal channel missing after restart")
    posts = requests.get(MATTERMOST + "/api/v4/channels/%s/posts?per_page=100" % channel["id"],
                         headers=headers, timeout=20)
    require(posts.ok, "Internal channel posts unavailable after restart")
    messages = [post.get("message", "") for post in posts.json().get("posts", {}).values()]
    require(any(expected_flag in message for message in messages),
            "Internal Web Flag post did not persist across restart")


def verify_ssh(expected_user_flag):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect("127.0.0.1", port=SSH_PORT, username="maildeliverer",
                   password=SSH_USER_PASSWORD, timeout=20, banner_timeout=20)
    try:
        _, stdout, stderr = client.exec_command("cat /home/maildeliverer/user.txt", timeout=20)
        actual = stdout.read().decode("utf-8", "replace").strip()
        status = stdout.channel.recv_exit_status()
        require(status == 0 and actual == expected_user_flag,
                "SSH User Flag or account state did not persist across restart")
    finally:
        client.close()


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    state = json.loads(STATE.read_text(encoding="utf-8"))
    verify_ticket(state)
    verify_mattermost(manifest["flags"]["web"], state["mattermost_username"])
    verify_ssh(manifest["flags"]["user"])
    print("PASS: ticket thread, verified Mattermost membership/posts and SSH account persist after target restart")


if __name__ == "__main__":
    main()
