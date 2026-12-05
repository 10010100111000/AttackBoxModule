#!/usr/bin/env python3
"""CI-only HTTP receiver for Request Baskets business and User Flag stage tests."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import hashlib
import json
from pathlib import Path

FLAG_PATH = Path("/tmp/sau-received-user-flag")
USER_PATH = Path("/tmp/sau-received-run-as")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, _format, *_args):
        return

    def _send(self, status, body=b"", content_type="text/plain"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        if self.path == "/healthz":
            self._send(200, b"ok")
            return
        if self.path == "/result":
            if not FLAG_PATH.is_file() or not USER_PATH.is_file():
                data = {"received": False}
            else:
                flag = FLAG_PATH.read_bytes()
                data = {
                    "received": True,
                    "user": USER_PATH.read_text().strip(),
                    "flag_sha256": hashlib.sha256(flag).hexdigest(),
                    "flag_length": len(flag),
                }
            self._send(200, json.dumps(data).encode(), "application/json")
            return
        self._send(404, b"not found")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        if self.path == "/normal":
            if body != b"ticket=normal-workflow":
                self._send(400, b"unexpected business payload")
                return
            self._send(200, b"business-ok")
            return
        if self.path == "/user-flag":
            FLAG_PATH.write_bytes(body)
            USER_PATH.write_text(self.headers.get("X-Run-As", "") + "\n")
            self._send(204)
            return
        self._send(404, b"not found")


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
