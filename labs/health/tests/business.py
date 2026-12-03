#!/usr/bin/env python3
"""Independent-client smoke for normal Health Monitoring Tool business flows."""
from __future__ import annotations
import http.cookiejar
import json
import os
import re
import time
from urllib.parse import urlencode, urlsplit
from urllib.error import HTTPError
from urllib.request import Request, build_opener, HTTPCookieProcessor, HTTPRedirectHandler

BASE = os.environ.get("HEALTH_BASE_URL", "http://127.0.0.1:18000")
RECEIVER_LOG = os.environ.get("HEALTH_RECEIVER_LOG", "/tmp/health-receiver.jsonl")
HEADERS = {"Host": "health.test"}

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class Client:
    def __init__(self):
        self.opener = build_opener(
            HTTPCookieProcessor(http.cookiejar.CookieJar()),
            NoRedirect(),
        )

    def request(self, path, data=None):
        body = urlencode(data).encode() if data is not None else None
        headers = dict(HEADERS)
        if body is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        req = Request(BASE + path, data=body, headers=headers)
        try:
            with self.opener.open(req, timeout=20) as response:
                return response.status, response.read().decode("utf-8", "replace")
        except HTTPError as error:
            if error.code in (301, 302, 303, 307, 308):
                location = error.headers.get("Location", "")
                parsed = urlsplit(location)
                if parsed.hostname in ("health.test", "127.0.0.1", None):
                    next_path = parsed.path or "/"
                    if parsed.query:
                        next_path += "?" + parsed.query
                    return self.request(next_path)
            return error.code, error.read().decode("utf-8", "replace")

def token_from(html: str) -> str:
    match = re.search(r'name="_token" value="([^"]+)"', html)
    if not match:
        raise AssertionError("Laravel CSRF token missing from rendered form")
    return match.group(1)

def home(client: Client) -> tuple[str, str]:
    status, html = client.request("/")
    assert status == 200
    assert "HTTP Monitoring Tool" in html
    assert "Configure Webhook" in html
    return html, token_from(html)

def callback_seen() -> dict:
    for _ in range(20):
        if os.path.isfile(RECEIVER_LOG):
            with open(RECEIVER_LOG, encoding="utf-8") as handle:
                lines = [line for line in handle if line.strip()]
            if lines:
                return json.loads(lines[-1])
        time.sleep(0.25)
    raise AssertionError("normal Test action did not deliver a webhook callback")

def main() -> None:
    client = Client()
    _, token = home(client)
    common = {
        "_token": token,
        "webhookUrl": "http://host.docker.internal:18080/webhook",
        "monitoredUrl": "http://host.docker.internal:18080/monitored",
        "frequency": "*/5 * * * *",
        "onlyError": "0",
    }

    payload = dict(common, action="Test")
    _, result = client.request("/webhook", payload)
    assert "The host is healthy!" in result, "Test action did not report a healthy target"
    callback = callback_seen()
    assert callback.get("health") == "up", "Webhook did not receive an up status"
    assert callback.get("body") == "monitor-target-ok", "Webhook body did not contain the monitored response"

    _, token = home(client)
    created = dict(common, _token=token, action="Create")
    _, details = client.request("/webhook", created)
    assert "Webhook Details" in details, "Create did not open the saved task detail page"
    task_id = re.search(r'<dd class="mono">([0-9a-f-]{36})</dd>', details)
    assert task_id, "Saved task UUID missing from task detail page"

    delete_token = token_from(details)
    _, deleted = client.request("/webhook", {
        "_token": delete_token,
        "id": task_id.group(1),
        "action": "Delete",
    })
    assert "The webhook was deleted!" in deleted, "Delete action did not confirm deletion"
    _, missing = client.request("/webhook/" + task_id.group(1))
    assert "Webhook was not found" in missing, "Deleted task detail remained accessible"

    _, token = home(client)
    invalid = dict(common, _token=token, monitoredUrl="http://127.0.0.1:3000/api/v1/users/search?q=rocky", action="Test")
    _, rejected = client.request("/webhook", invalid)
    assert "not allowed" in rejected, "Normal URL validation did not reject a direct loopback URL"

    # onlyError suppresses delivery for a healthy host, but the Test result
    # must still report the actual health state to the user.
    _, token = home(client)
    only_error = dict(common, _token=token, action="Test", onlyError="1")
    _, healthy_suppressed = client.request("/webhook", only_error)
    assert "The host is healthy!" in healthy_suppressed, "onlyError misreported a healthy monitored host"
    _, token = home(client)
    invalid_cron = dict(common, _token=token, action="Create", frequency="not-a-cron")
    _, cron_error = client.request("/webhook", invalid_cron)
    assert "valid cron expression" in cron_error.lower(), "invalid cron expression was accepted"
    _, token = home(client)
    valid_cron = dict(common, _token=token, action="Create", frequency="*/15 * * * *")
    _, valid_details = client.request("/webhook", valid_cron)
    assert "Webhook Details" in valid_details, "valid cron expression was rejected"
    print("PASS: onlyError healthy feedback and cron-expression validation")
    print("PASS: homepage, Test + webhook delivery, Create + detail, Delete + not-found, loopback URL validation")

if __name__ == "__main__":
    main()
