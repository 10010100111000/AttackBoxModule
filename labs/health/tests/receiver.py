#!/usr/bin/env python3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from urllib.parse import parse_qs, urlsplit

LOG_PATH = os.environ.get("HEALTH_RECEIVER_LOG", "/tmp/health-receiver.jsonl")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlsplit(self.path)
        if parsed.path == "/monitored":
            body = b"monitor-target-ok"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/redirect":
            target = parse_qs(parsed.query).get("to", [""])[0]
            if not target.startswith("http://127.0.0.1:3000/api/v1/users/search?"):
                self.send_error(400)
                return
            self.send_response(302)
            self.send_header("Location", target)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            payload = {"raw": raw.decode("utf-8", "replace")}
        with open(LOG_PATH, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload) + "\n")
        self.send_response(204)
        self.end_headers()

    def log_message(self, *_args):
        pass

ThreadingHTTPServer(("0.0.0.0", 18080), Handler).serve_forever()
