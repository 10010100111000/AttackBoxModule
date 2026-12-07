#!/usr/bin/env python3
import os

import requests

TARGET = os.environ.get("TARGET", "http://127.0.0.1:8080").rstrip("/")


def main():
    health = requests.get(TARGET + "/health", timeout=10)
    assert health.status_code == 200 and health.text.strip() == "ok"

    login = requests.post(
        TARGET + "/api/auth/login",
        json={"username": "analyst", "password": "Analyst!2026"},
        timeout=10,
    )
    assert login.status_code == 200, "Seeded account did not survive application restart"
    token = login.json()["token"]
    profile = requests.get(
        TARGET + "/api/profile",
        headers={"Authorization": "Bearer " + token},
        timeout=10,
    )
    assert profile.status_code == 200
    assert profile.json()["display_name"] == "Alex Morgan Jr", "Profile update was overwritten during restart"
    announcements = requests.get(TARGET + "/api/announcements", timeout=10)
    assert announcements.status_code == 200 and len(announcements.json()) >= 2
    print("PASS: account, profile update and announcement data persist across application restart")


if __name__ == "__main__":
    main()
