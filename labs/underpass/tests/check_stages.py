#!/usr/bin/env python3
"""Underpass stage checks from an isolated, unprivileged network client.

Each stage starts at the privilege it needs; the tests do not repeat earlier
reconnaissance or use docker exec, local target files, or runtime Flag injection.
"""
import argparse
import ipaddress
import ipaddress
import fcntl
import json
import os
import pty
import re
import select
import signal
import socket
import struct
import subprocess
import termios
import time

HOST = os.environ.get("TARGET_HOST", "127.0.0.1")
ipaddress.ip_address(HOST)
SSH_USER = "svcMosh"
SSH_PASSWORD = os.environ.get("UNDERPASS_SSH_PASSWORD", "underwaterfriends")
MANIFEST = os.environ.get("FLAG_MANIFEST", "/opt/staged-tests/manifest.json")

def expected_flags():
    with open(MANIFEST, encoding="utf-8") as handle:
        manifest = json.load(handle)
    assert manifest["version"] == "0.1.0"
    return manifest["flags"]

def ssh_run(command):
    args = [
        "sshpass", "-e", "ssh",
        "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null",
        "-o", "ConnectTimeout=8",
        "-o", "PreferredAuthentications=password",
        "-o", "PubkeyAuthentication=no",
        "-o", "LogLevel=ERROR",
        f"{SSH_USER}@{HOST}", command,
    ]
    env = dict(os.environ, SSHPASS=SSH_PASSWORD)
    proc = subprocess.run(args, capture_output=True, text=True,
                          timeout=20, env=env, check=False)
    if proc.returncode:
        raise RuntimeError(f"remote SSH returned {proc.returncode}: {proc.stderr[:250]}")
    return proc.stdout

def check_user(expected):
    username = ssh_run("id -un").strip()
    if username != SSH_USER:
        raise AssertionError(f"unexpected account: {username}")
    value = ssh_run("cat /home/svcMosh/user.txt").strip()
    if value != expected:
        raise AssertionError("User Flag read over SSH differs from Challenge answer")
    print("PASS: stage User | independent SSH authentication -> actual user.txt -> exact Challenge Flag", flush=True)

def check_root(expected):
    # Start this stage at the already-known SSH foothold, not at SNMP or HTTP.
    result = ssh_run("sudo -n /usr/bin/mosh-server new -p 60002")
    match = re.search(r"MOSH CONNECT\s+60002\s+(\S+)", result)
    if not match:
        raise AssertionError("privileged mosh-server did not supply genuine UDP connection parameters")
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 35, 125, 0, 0))
    env = dict(os.environ, MOSH_KEY=match.group(1), TERM="xterm", LANG="C.UTF-8")
    client = subprocess.Popen(
        ["mosh-client", socket.gethostbyname(HOST), "60002"], stdin=slave, stdout=slave, stderr=slave,
        env=env, start_new_session=True,
    )
    os.close(slave)
    received = bytearray()
    # The text sent does not contain either Flag. Only the real remote process
    # can generate the marker followed by the file contents.
    command = b'printf "TTPROOT_%s_%s\\n" "$(id -u)" "$(cat /root/root.txt)"\r'
    deadline = time.monotonic() + 35
    last_sent = 0.0
    try:
        while time.monotonic() < deadline:
            if client.poll() is not None:
                raise AssertionError(f"mosh-client exited before terminal reply ({client.returncode}); terminal={bytes(received)[-1000:]!r}")
            now = time.monotonic()
            if now - last_sent > 3.0:
                os.write(master, command)
                last_sent = now
            ready, _, _ = select.select([master], [], [], 0.6)
            if ready:
                try:
                    data = os.read(master, 32768)
                except OSError:
                    data = b""
                received.extend(data)
                if len(received) > 150000:
                    received = received[-100000:]
                # Mosh renders to an ANSI terminal, possibly splitting lines.
                visible = re.sub(rb"\x1b\[[0-9;?]*[ -/]*[@-~]", b"", bytes(received))
                m = re.search(rb"TTPROOT_([0-9]+)_(TTP\{[a-z2-7]{16}\})", visible)
                if m:
                    if m.group(1) != b"0":
                        raise AssertionError("Mosh command was not executed by root")
                    if m.group(2).decode("ascii") != expected:
                        raise AssertionError("Root Flag over Mosh UDP differs from Challenge answer")
                    print("PASS: stage Root | SSH foothold -> sudo Mosh UDP PTY -> UID 0 -> actual root.txt -> exact Challenge Flag", flush=True)
                    return
        raise AssertionError("Mosh client received no matching interactive root.txt response over UDP")
    finally:
        if client.poll() is None:
            client.send_signal(signal.SIGTERM)
        try:
            client.wait(timeout=3)
        except subprocess.TimeoutExpired:
            client.kill()
            client.wait(timeout=3)
        os.close(master)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("user", "root"), required=True)
    args = parser.parse_args()
    flags = expected_flags()
    if args.stage == "user":
        check_user(flags["user"])
    else:
        check_root(flags["root"])

if __name__ == "__main__":
    main()
