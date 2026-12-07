#!/usr/local/bin/python
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

LOG = "/tmp/oouch-callback-code.json"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        payload = {
            "path": parsed.path,
            "code": query.get("code", [""])[0],
            "state": query.get("state", [""])[0],
        }
        with open(LOG, "w") as handle:
            json.dump(payload, handle)
        body = b"Callback received"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        return


if __name__ == "__main__":
    if os.path.exists(LOG):
        os.unlink(LOG)
    HTTPServer(("0.0.0.0", 9001), Handler).serve_forever()
