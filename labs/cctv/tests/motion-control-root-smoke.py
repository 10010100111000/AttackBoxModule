#!/usr/bin/env python3
"""Verify the original unauthenticated Motion 4.7.1 Beyond Root route over SSH."""
from __future__ import annotations

import os
import shlex
import subprocess
import time
import urllib.parse

SSH_HOST = os.environ.get("CCTV_SSH_HOST", "127.0.0.1")
SSH_PORT = int(os.environ.get("CCTV_SSH_PORT", "12222"))
MARK_PASSWORD = os.environ.get("CCTV_MARK_PASSWORD", "")
MARKER_DIR = "/tmp/cctv-motion-control-2026"
MARKER = MARKER_DIR + "/proof"
SSH_OPTIONS = [
    "-o", "StrictHostKeyChecking=no",
    "-o", "UserKnownHostsFile=/dev/null",
    "-o", "PreferredAuthentications=password",
    "-o", "PubkeyAuthentication=no",
    "-o", "ConnectTimeout=5",
    "-o", "LogLevel=ERROR",
    "-p", str(SSH_PORT),
]


def mark_ssh(command: str, timeout: int = 20) -> str:
    result = subprocess.run(
        ["sshpass", "-p", MARK_PASSWORD, "ssh", *SSH_OPTIONS,
         f"mark@{SSH_HOST}", command],
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"SSH command as mark failed ({result.returncode}): {result.stderr.strip()}"
        )
    return result.stdout.strip()


def set_config(name: str, value: str) -> str:
    encoded_value = urllib.parse.quote(value, safe="/()")
    url = f"http://127.0.0.1:7999/1/config/set?{name}={encoded_value}"
    output = mark_ssh(f"curl -fsS --max-time 8 {shlex.quote(url)}")
    print(f"Motion control {name}: {output!r}", flush=True)
    return output


def main() -> None:
    if not MARK_PASSWORD:
        raise SystemExit("mark SSH password is required")
    mark_ssh(f"install -d -m 0755 {MARKER_DIR} && rm -f {MARKER}")

    cleanup_error = None
    try:
        set_config("picture_output", "on")
        set_config("picture_filename", f"$(touch {MARKER})")
        set_config("emulate_motion", "on")

        # touch creates a zero-byte proof: test existence and root ownership, not size.
        wait_command = (
            f"for attempt in $(seq 1 60); do "
            f"if [ -e {MARKER} ] && [ \"$(stat -c %u {MARKER})\" = 0 ]; then "
            f"stat -c %u {MARKER}; exit 0; fi; sleep 1; done; exit 1"
        )
        marker_owner = mark_ssh(wait_command, timeout=70)
        if marker_owner != "0":
            raise RuntimeError("Motion control command injection did not execute as root")

    finally:
        try:
            set_config("emulate_motion", "off")
            set_config("picture_output", "off")
            set_config("picture_filename", "")
        except Exception as error:
            cleanup_error = error
        try:
            mark_ssh(f"rm -rf {MARKER_DIR}", timeout=10)
        except Exception as error:
            cleanup_error = cleanup_error or error

    if cleanup_error is not None:
        raise RuntimeError(f"Motion Beyond Root cleanup failed: {cleanup_error}") from cleanup_error

    print("Separate Motion 4.7.1 Beyond Root path via mark SSH: PASS")


if __name__ == "__main__":
    main()
