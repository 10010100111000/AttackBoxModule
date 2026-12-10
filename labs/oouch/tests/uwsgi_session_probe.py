#!/usr/local/bin/python
import socket
import struct
import sys

sys.path.insert(0, "/opt/oouch/consumer")

from app import User, app
from flask import session
from flask.sessions import SecureCookieSessionInterface
from flask_login import login_user
from flask_wtf.csrf import generate_csrf


def pack_uwsgi(values):
    encoded = []
    for key, value in values.items():
        key_bytes = key.encode("utf-8")
        value_bytes = value.encode("utf-8")
        encoded.append(
            struct.pack("<H", len(key_bytes)) + key_bytes
            + struct.pack("<H", len(value_bytes)) + value_bytes
        )
    payload = b"".join(encoded)
    return struct.pack("<BHB", 0, len(payload), 0) + payload


def main():
    with app.test_request_context("/contact"):
        user = User.query.filter_by(username="qtc").first()
        if user is None:
            raise SystemExit("qtc consumer account is missing")
        login_user(user)
        csrf_token = generate_csrf()
        serializer = SecureCookieSessionInterface().get_signing_serializer(app)
        cookie = serializer.dumps(dict(session))

    values = {
        "SERVER_PROTOCOL": "HTTP/1.1",
        "PATH_INFO": "/contact",
        "REQUEST_METHOD": "GET",
        "REQUEST_URI": "/contact",
        "HTTP_HOST": "consumer.oouch.trytopwn.test:5000",
        "HTTP_COOKIE": "session=" + cookie,
        "SERVER_NAME": "consumer.oouch.trytopwn.test",
        "SERVER_PORT": "5000",
        "REMOTE_ADDR": "198.51.100.77",
    }
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
        client.settimeout(10)
        client.connect("/tmp/uwsgi.socket")
        client.sendall(pack_uwsgi(values))
        chunks = []
        while True:
            try:
                chunk = client.recv(4096)
            except socket.timeout:
                break
            if not chunk:
                break
            chunks.append(chunk)
    raw = b"".join(chunks)
    print("SESSION PROBE:", repr(raw[:1200]))
    if b"200 OK" not in raw:
        raise SystemExit("qtc session did not reach an authenticated contact page")
    if b"Contact the administrator" not in raw:
        raise SystemExit("qtc session response did not render the contact page")
    print("PASS: a real Flask-Login qtc session authenticates over the uWSGI socket")


if __name__ == "__main__":
    main()
