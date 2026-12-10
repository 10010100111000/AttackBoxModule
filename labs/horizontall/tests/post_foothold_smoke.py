#!/usr/bin/env python3
"""Verify the post-foothold path from a network-isolated player container.

CI provisions a one-use SSH key after the target is running. This test does
not claim to validate the Strapi command-injection step that would normally
install that key; it validates what a real player can do after the foothold.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import time
from pathlib import Path

import requests

TARGET = os.environ.get("TARGET_HOST", "target")
EXPECTED_USER_SHA256 = os.environ["EXPECTED_USER_SHA256"]
KEY = Path("/run/player/id_ed25519")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit("FAIL: " + message)


def ssh(*remote_command: str, timeout: int = 20) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "ssh",
            "-i", str(KEY),
            "-o", "BatchMode=yes",
            "-o", "StrictHostKeyChecking=no",
            "-o", "UserKnownHostsFile=/dev/null",
            "-o", "LogLevel=ERROR",
            "-o", "ConnectTimeout=8",
            f"strapi@{TARGET}",
            *remote_command,
        ],
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def main() -> None:
    require(KEY.is_file(), "the ephemeral player SSH key was not mounted")
    require(KEY.stat().st_mode & 0o077 == 0, "the mounted private key permissions are too broad")

    identity = ssh("id -u && id -un")
    require(identity.returncode == 0, "SSH authentication as strapi failed")
    require(identity.stdout.strip().splitlines() == ["1001", "strapi"],
            "SSH session did not run as UID 1001 strapi")

    user = ssh("cat /home/developer/user.txt")
    require(user.returncode == 0, "strapi SSH session could not read the User Flag")
    flag = user.stdout.strip()
    require(flag.startswith("TTP{") and flag.endswith("}"),
            "the User Flag response did not match the expected format")
    actual_digest = hashlib.sha256(flag.encode()).hexdigest()
    require(actual_digest == EXPECTED_USER_SHA256,
            "the SSH-retrieved User Flag did not match the release manifest")

    root_access = ssh("test -r /root/root.txt")
    require(root_access.returncode != 0,
            "the strapi account unexpectedly has read access to the Root Flag")
    print("PASS: isolated player SSH session is strapi, retrieves the User Flag, and cannot read the Root Flag")

    tunnel = subprocess.Popen(
        [
            "ssh",
            "-i", str(KEY),
            "-o", "BatchMode=yes",
            "-o", "StrictHostKeyChecking=no",
            "-o", "UserKnownHostsFile=/dev/null",
            "-o", "LogLevel=ERROR",
            "-o", "ExitOnForwardFailure=yes",
            "-N",
            "-L", "18000:127.0.0.1:8000",
            f"strapi@{TARGET}",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        deadline = time.monotonic() + 30
        response = None
        while time.monotonic() < deadline:
            if tunnel.poll() is not None:
                raise SystemExit("FAIL: SSH local-forward process exited")
            try:
                response = requests.get("http://127.0.0.1:18000/", timeout=3)
                if response.status_code == 200:
                    break
            except requests.RequestException:
                time.sleep(1)
        require(response is not None and response.status_code == 200,
                "SSH local forwarding did not reach Laravel")

        profiles = requests.get("http://127.0.0.1:18000/profiles", timeout=20)
        require(profiles.status_code == 500,
                "Laravel /profiles did not return its expected debug exception")
        require(
            "/home/developer/myproject/resources/views/profile/index.blade.php" in profiles.text,
            "Laravel debug response did not disclose the expected profile view path",
        )
        print("PASS: isolated player container reaches the loopback-only Laravel service through SSH forwarding")
    finally:
        tunnel.terminate()
        try:
            tunnel.wait(timeout=10)
        except subprocess.TimeoutExpired:
            tunnel.kill()


if __name__ == "__main__":
    main()
