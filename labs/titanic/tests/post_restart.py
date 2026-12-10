from __future__ import annotations

import base64
import os
import subprocess

import requests

TARGET = os.environ.get("TARGET_URL", "http://titanic-target")
HOST = os.environ.get("TARGET_HOST", "titanic-target")
EXPECTED_ARCHIVE = os.environ["EXPECTED_ARCHIVE_FLAG"]
EXPECTED_GITEA = os.environ["EXPECTED_GITEA_FLAG"]
EXPECTED_USER = os.environ["EXPECTED_USER_FLAG"]
SSH_OPTS = [
    "-o", "StrictHostKeyChecking=no",
    "-o", "UserKnownHostsFile=/dev/null",
    "-o", "LogLevel=ERROR",
    "-o", "ConnectTimeout=5",
    "-o", "PreferredAuthentications=password",
    "-o", "PubkeyAuthentication=no",
]


def content(http, headers, repository_path, auth=None):
    response = http.get(
        TARGET + "/api/v1/repos/developer/" + repository_path,
        headers=headers,
        auth=auth,
        timeout=10,
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload.get("encoding") == "base64"
    return base64.b64decode(payload["content"]).decode("utf-8")


def main():
    http = requests.Session()
    public = {"Host": "titanic.trytopwn.test"}
    dev = {"Host": "dev.titanic.trytopwn.test"}

    assert http.get(TARGET + "/", headers=public, timeout=10).status_code == 200
    assert http.get(
        TARGET + "/developer/flask-app",
        headers=dev,
        allow_redirects=False,
        timeout=10,
    ).status_code == 200

    deployment = content(
        http,
        dev,
        "docker-config/contents/backup/booking-export.env.example?ref=main",
    )
    archive_path = next(
        line.split("=", 1)[1].strip()
        for line in deployment.splitlines()
        if line.startswith("BOOKING_ARCHIVE_PATH=")
    )
    archive = http.get(
        TARGET + "/download",
        headers=public,
        params={"ticket": archive_path},
        timeout=10,
    )
    assert archive.status_code == 200
    assert EXPECTED_ARCHIVE in [
        item.get("reconciliation_reference")
        for item in archive.json().get("bookings", [])
    ]

    private_repo = http.get(
        TARGET + "/api/v1/repos/developer/ops-runbook",
        headers=dev,
        auth=("developer", "25282528"),
        timeout=10,
    )
    assert private_repo.status_code == 200 and private_repo.json().get("private") is True
    runbook = content(
        http,
        dev,
        "ops-runbook/contents/runbooks/incident-response.md?ref=main",
        auth=("developer", "25282528"),
    )
    assert EXPECTED_GITEA in runbook

    user = subprocess.run(
        [
            "sshpass", "-p", "25282528", "ssh", *SSH_OPTS,
            f"developer@{HOST}", "cat /home/developer/user.txt",
        ],
        capture_output=True,
        text=True,
        timeout=15,
        check=True,
    )
    assert user.stdout.strip() == EXPECTED_USER
    print("PASS: Archive, private Gitea and SSH User Flags survive target restart")


if __name__ == "__main__":
    main()
