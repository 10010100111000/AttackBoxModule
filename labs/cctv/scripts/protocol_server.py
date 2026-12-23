#!/usr/bin/env python3
import os
import socketserver
from datetime import datetime
from pathlib import Path

USERNAME = os.environ.get("PROTOCOL_USER", "sa_mark")
PASSWORD = os.environ.get("PROTOCOL_PASSWORD", "")
LOG_PATH = Path("/opt/video/backups/server.log")


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.connection.settimeout(5)
        auth = self.rfile.readline(4096).decode("utf-8", "replace").strip()
        command = self.rfile.readline(4096).decode("utf-8", "replace").strip()

        fields = auth.split(" ", 2)
        valid = len(fields) == 3 and fields[0] == "AUTH"
        valid = valid and fields[1] == USERNAME and fields[2] == PASSWORD

        if not valid:
            self.wfile.write(b"AUTH FAILED\n")
            return

        self.wfile.write(b"AUTH OK\n")
        command_fields = command.split(" ", 1)
        action = command_fields[1] if len(command_fields) == 2 and command_fields[0] == "COMMAND" else "unknown"
        if action not in ("status", "disk-info"):
            self.wfile.write(b"COMMAND REJECTED\n")
            return

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"Authorization as {USERNAME} successful. Command issued: {action}. Outcome: success. {timestamp}\n"
        with LOG_PATH.open("a", encoding="utf-8") as log:
            log.write(line)
        self.wfile.write(f"OK {action}\n".encode("utf-8"))


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.touch(exist_ok=True)
    os.chmod(LOG_PATH, 0o644)
    with Server(("127.0.0.1", 5000), Handler) as server:
        server.serve_forever()
