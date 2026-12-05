#!/usr/bin/python3.8
import os
import socket
import subprocess
import urllib.request

# Check ordinary, read-only monitoring pages and their visible routes.
# Do not start captures or mutate application state in recurring health probes.
def read_page(path, expected):
    with urllib.request.urlopen("http://127.0.0.1" + path, timeout=3) as response:
        assert response.status == 200, path
        body = response.read().decode("utf-8", errors="replace")
    for marker in expected:
        assert marker in body, (path, marker)
    return body


home = read_page(
    "/",
    ("Security Dashboard", "Network activity", "Nathan", "Dashboard",
     "Security Snapshot", "IP Config", "Network Status")
)
for route in ("/", "/dashboard", "/capture", "/ip", "/netstat"):
    assert 'href="' + route + '"' in home, ("missing visible navigation link", route)

read_page("/dashboard", ("Security Dashboard", "Network activity", "Recent captures", "New Snapshot"))
read_page("/ip", ("IP Config", "<pre>", "lo", "127.0.0.1"))
read_page("/netstat", ("Network Status", "<pre>", "LISTEN"))
read_page("/data/0", ("Capture 0", "Download PCAP"))
with urllib.request.urlopen("http://127.0.0.1/download/0", timeout=3) as response:
    assert response.status == 200
read_page("/static/style.css", (".sidebar", ".card", "@media(max-width:750px)"))

for port, prefix in ((21, b"220"), (22, b"SSH-2.0-")):
    with socket.create_connection(("127.0.0.1", port), timeout=3) as sock:
        assert sock.recv(160).startswith(prefix)

assert os.path.isfile("/pcaps/0.pcap") and os.path.getsize("/pcaps/0.pcap") > 24
caps = subprocess.check_output(["getcap", "/usr/bin/python3.8"], text=True)
assert "cap_setuid" in caps
