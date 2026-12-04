#!/usr/bin/env python3
"""Engineering-only checks for Outbound seed placement; this is not player exploitation."""

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import sys
import time
from pathlib import Path


def run(command: list[str], *, check: bool = True) -> str:
    result = subprocess.run(command, capture_output=True, text=True)
    if check and result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(f"engineering check failed: {' '.join(command[:4])}: {detail}")
    return result.stdout


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--container", default="outbound-ci")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "flags/releases/0.1.0.json",
    )
    args = parser.parse_args()

    release = json.loads(args.manifest.read_text(encoding="utf-8"))
    flags = release["flags"]
    container = args.container

    # Verify the immutable seed files in the image without printing their contents.
    for name in ("web", "mail", "user", "root"):
        actual = run(["docker", "exec", container, "cat", f"/opt/outbound/flags/{name}.txt"]).strip()
        require(actual == flags[name], f"{name} seed file does not match the release manifest")

    # The Web checkpoint is an ordinary Roundcube identity field scoped to Jacob.
    signature = run([
        "docker", "exec", container, "mariadb",
        "--protocol=socket", "--socket=/run/mysqld/mysqld.sock",
        "-uroot", "-N", "roundcube", "-e",
        "SELECT i.signature FROM identities i JOIN users u ON u.user_id=i.user_id "
        "WHERE u.username='jacob' ORDER BY i.standard DESC LIMIT 1",
    ])
    require(flags["web"] in signature, "Web checkpoint is absent from Jacob's Roundcube identity")

    # The Mail checkpoint must have been delivered to a real Jacob Maildir message.
    mail_found = False
    for _ in range(30):
        result = subprocess.run(
            [
                "docker", "exec", container, "sh", "-lc",
                "grep -R -F -- " + shlex.quote(flags["mail"]) +
                " /home/jacob/Maildir/new /home/jacob/Maildir/cur",
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            mail_found = True
            break
        time.sleep(1)
    require(mail_found, "Mail checkpoint was not delivered to Jacob's real Maildir")

    # User and Root checkpoints must have the intended ownership boundary.
    user_flag = run(["docker", "exec", container, "cat", "/home/jacob/user.txt"]).strip()
    root_flag = run(["docker", "exec", container, "cat", "/root/root.txt"]).strip()
    require(user_flag == flags["user"], "User Flag file does not match the release manifest")
    require(root_flag == flags["root"], "Root Flag file does not match the release manifest")

    user_mode = run(["docker", "exec", container, "stat", "-c", "%a:%U:%G", "/home/jacob/user.txt"]).strip()
    root_mode = run(["docker", "exec", container, "stat", "-c", "%a:%U:%G", "/root/root.txt"]).strip()
    require(user_mode == "640:root:jacob", "User Flag ownership or mode is incorrect")
    require(root_mode == "600:root:root", "Root Flag ownership or mode is incorrect")

    # Exercise the real below 0.8.0 root-log initialization. This verifies the
    # vulnerable permission side effect only; it does not perform the symlink exploit.
    subprocess.run(
        [
            "docker", "exec", "--user", "jacob", container, "sh", "-c",
            "timeout 3 sudo /usr/bin/below >/tmp/outbound-below-smoke.log 2>&1 || true",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    below_dir_mode = run(["docker", "exec", container, "stat", "-c", "%a", "/var/log/below"]).strip()
    below_root_log_mode = run(["docker", "exec", container, "stat", "-c", "%a", "/var/log/below/error_root.log"]).strip()
    require(below_dir_mode == "777", "below 0.8.0 did not create a world-writable log directory")
    require(below_root_log_mode == "666", "below 0.8.0 did not create a world-writable root log")

    print("Outbound Flag initialization and placement: PASS (engineering check; not player exploitation)")
    print("Outbound below 0.8.0 root-log permission side effect: PASS (engineering check; no symlink exploit)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
