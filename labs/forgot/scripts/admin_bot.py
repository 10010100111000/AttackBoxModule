import ipaddress
import time
from urllib.parse import urlparse

import mysql.connector
import requests

DB = {
    "host": "127.0.0.1",
    "database": "app",
    "user": "diego",
    "password": "dCb#1!x0%gjq",
}
BASE_URL = "http://forgot.trytopwn.test"
PRIVATE_CALLBACK_NETWORKS = tuple(
    ipaddress.ip_network(network)
    for network in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "dCvbgFh345_368352c@!"


def connect_db():
    return mysql.connector.connect(**DB)


def is_private_callback(url):
    parsed = urlparse(url)
    if parsed.scheme != "http" or not parsed.hostname:
        return False
    try:
        address = ipaddress.ip_address(parsed.hostname)
    except ValueError:
        return False
    return address.is_loopback or any(
        address in network for network in PRIVATE_CALLBACK_NETWORKS
    )


def is_helpdesk_link(url):
    parsed = urlparse(url)
    return (
        parsed.scheme == "http"
        and parsed.hostname in {"forgot.trytopwn.test", "127.0.0.1", "localhost"}
        and parsed.port is None
    )


def admin_session():
    client = requests.Session()
    response = client.post(
        BASE_URL + "/login",
        data={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD},
        timeout=(3, 8),
        allow_redirects=True,
    )
    if response.status_code >= 400 or "session" not in client.cookies:
        raise RuntimeError("administrator login did not establish a session")
    return client


def process_password_resets():
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT token, link FROM forgot WHERE visited = 0 ORDER BY created_at"
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    for token, link in rows:
        if not is_private_callback(link):
            conn = connect_db()
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE forgot SET visited = 1 WHERE token = %s", (token,)
                )
                conn.commit()
            finally:
                conn.close()
            continue

        try:
            # This is the original reset-link visitor: the URL is generated
            # from the incoming Host header, so the request returns to the
            # player's private lab listener with the reset token in its path.
            requests.get(link, timeout=(3, 8), allow_redirects=False)
        except requests.RequestException:
            continue

        conn = connect_db()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE forgot SET visited = 1 WHERE token = %s", (token,)
            )
            conn.commit()
        finally:
            conn.close()


def process_escalations(client):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, link FROM escalate WHERE visited = 0 ORDER BY created_at"
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    for row_id, link in rows:
        if not is_helpdesk_link(link):
            continue
        try:
            # Keep the administrator's authenticated cookie jar. The request
            # goes through Varnish, not directly to Flask. The original
            # wildcard route /admin_tickets/<path:path> ignores the suffix;
            # the /static segment makes this authenticated admin response
            # eligible for the original shared-cache behavior.
            client.get(link, timeout=(3, 8), allow_redirects=True)
        except requests.RequestException:
            continue

        conn = connect_db()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE escalate SET visited = 1 WHERE id = %s", (row_id,)
            )
            conn.commit()
        finally:
            conn.close()


def main():
    client = None
    while True:
        try:
            process_password_resets()
            if client is None:
                client = admin_session()
            process_escalations(client)
        except Exception as exc:
            print("[admin-bot] retrying after error: {}".format(exc), flush=True)
            client = None
        time.sleep(1)


if __name__ == "__main__":
    main()
