#!/usr/bin/env python3
import os
import socket
import time
from itertools import cycle

HOST = os.environ.get("PROTOCOL_HOST", "127.0.0.1")
PORT = int(os.environ.get("PROTOCOL_PORT", "5000"))
USERNAME = os.environ.get("PROTOCOL_USER", "sa_mark")
PASSWORD = os.environ.get("PROTOCOL_PASSWORD", "")
COMMANDS = cycle(("status", "disk-info", "status"))


def exchange():
    command = next(COMMANDS)
    payload = f"AUTH {USERNAME} {PASSWORD}\nCOMMAND {command}\n".encode("utf-8")
    with socket.create_connection((HOST, PORT), timeout=5) as connection:
        connection.sendall(payload)
        connection.settimeout(5)
        connection.recv(1024)


if __name__ == "__main__":
    while True:
        try:
            exchange()
        except OSError:
            pass
        time.sleep(28)
