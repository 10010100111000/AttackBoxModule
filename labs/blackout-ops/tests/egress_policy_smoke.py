#!/usr/bin/env python3
import ipaddress
import os
import socket
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import requests

BASE = os.environ.get("TARGET_URL", "http://blackout-ops-target:1337").rstrip("/")
CALLBACK_PORT = 8088
received = threading.Event()
requests_seen = []

class ProbeHandler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def do_GET(self):
        requests_seen.append(self.path)
        received.set()
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(b"<!doctype html><title>egress probe</title>")

server = ThreadingHTTPServer(("0.0.0.0", CALLBACK_PORT), ProbeHandler)
peer_ip = socket.gethostbyname("attacker.test")
assert not ipaddress.ip_address(peer_ip).is_loopback, peer_ip
threading.Thread(target=server.serve_forever, daemon=True).start()
with socket.create_connection((peer_ip, CALLBACK_PORT), timeout=3):
    pass
session = requests.Session()

def gql(query, variables=None):
    response = session.post(
        BASE + "/graphql",
        json={"query": query, "variables": variables or {}},
        timeout=15
    )
    response.raise_for_status()
    result = response.json()
    assert "errors" not in result, result.get("errors")
    return result["data"]

email = "egress-" + uuid.uuid4().hex[:8] + "@blackout.ttp"
password = "Blackout-Ops-2026"

user = gql(
    "mutation($email:String!,$password:String!){register(email:$email,password:$password){id inviteCode verified}}",
    {"email": email, "password": password}
)["register"]
assert user["verified"] is False

login = gql(
    "mutation($email:String!,$password:String!){login(email:$email,password:$password){id verified}}",
    {"email": email, "password": password}
)["login"]
assert login["verified"] is False

verified = gql(
    "mutation($code:String!){verifyAccount(inviteCode:$code){id verified}}",
    {"code": user["inviteCode"]}
)["verifyAccount"]
assert verified["verified"] is True

probe_url = "http://attacker.test:" + str(CALLBACK_PORT) + "/egress-" + uuid.uuid4().hex
report = gql(
    "mutation($title:String!,$details:String!,$url:String){submitIncidentReport(title:$title,details:$details,evidenceUrl:$url){id status}}",
    {
        "title": "Outbound browser policy probe",
        "details": "The reviewer must not reach this external test endpoint.",
        "url": probe_url
    }
)["submitIncidentReport"]
assert report["status"] == "PENDING"

# HTML bot smoke runs before this test and proves the same browser can reach
# the target's loopback app. Here only the non-loopback peer must be blocked.
if received.wait(18):
    raise SystemExit("Admin browser reached a non-loopback endpoint: " + repr(requests_seen))

server.shutdown()
print("BLACKOUT OPS ADMIN BROWSER EGRESS BLOCK PASS")
