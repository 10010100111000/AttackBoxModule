#!/usr/bin/env python3
"""Seed the original-style Delivery Internal channel using Mattermost's REST API."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Optional

BASE = "http://127.0.0.1:8065/api/v4"
ROOT_EMAIL = "root@delivery.trytopwn.test"
ROOT_USER = "root"
ROOT_PASSWORD = os.environ.get("MM_ROOT_PASSWORD", "PleaseSubscribe!21")
WEB_FLAG_PATH = Path(os.environ.get("DELIVERY_WEB_FLAG", "/opt/delivery/flags/web.txt"))


def request(method: str, path: str, token: Optional[str] = None, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            body = response.read()
            return response.headers, json.loads(body) if body else None
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        raise RuntimeError("%s %s returned %s: %s" % (method, path, exc.code, body[:400])) from exc


def wait_server():
    for _ in range(90):
        try:
            request("GET", "/system/ping")
            return
        except Exception:
            time.sleep(2)
    raise RuntimeError("Mattermost API did not become ready")


def main():
    wait_server()
    headers, _ = request("POST", "/users/login", payload={
        "login_id": ROOT_USER,
        "password": ROOT_PASSWORD,
    })
    token = headers.get("Token")
    if not token:
        raise RuntimeError("Mattermost root login did not return an API token")

    _, team = request("GET", "/teams/name/delivery", token)
    _, user = request("GET", "/users/username/root", token)
    team_id = team["id"]
    user_id = user["id"]

    _, channels = request("GET", "/teams/%s/channels" % team_id, token)
    channel = next((item for item in channels if item["name"] == "internal"), None)
    if channel is None:
        _, channel = request("POST", "/channels", token, {
            "team_id": team_id,
            "name": "internal",
            "display_name": "Internal",
            "type": "O",
            "purpose": "Internal operations and team announcements",
            "header": "Delivery internal operations",
        })
    channel_id = channel["id"]

    _, posts = request("GET", "/channels/%s/posts?per_page=100" % channel_id, token)
    existing = [post.get("message", "") for post in posts.get("posts", {}).values()]
    web_flag = WEB_FLAG_PATH.read_text(encoding="utf-8").strip()

    messages = [
        "maildeliverer:Youve_G0t_Mail!\n\nThe account is used for routine mail delivery and host maintenance.",
        "Password hygiene reminder: the root account uses a variation of our shared base phrase, PleaseSubscribe!, followed by two digits.",
        "Internal compliance reference: " + web_flag,
    ]
    for message in messages:
        if message not in existing:
            request("POST", "/posts", token, {
                "channel_id": channel_id,
                "message": message,
            })

    # Confirm that all seeded posts are visible through Mattermost's own API
    # before the container is allowed to report healthy.
    _, verified_posts = request("GET", "/channels/%s/posts?per_page=100" % channel_id, token)
    verified = [post.get("message", "") for post in verified_posts.get("posts", {}).values()]
    missing = [message for message in messages if message not in verified]
    if missing:
        raise RuntimeError("Mattermost Internal seed verification failed: %s posts missing" % len(missing))
    print("Mattermost Internal channel and all %s operational posts are ready" % len(messages), flush=True)


if __name__ == "__main__":
    main()
