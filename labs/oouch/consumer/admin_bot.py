import os
import re
import time
from urllib.parse import urlsplit

import requests
from app import app, db, ContactMessage

URL_PATTERN = re.compile(r"https?://[^\s<>\"']+", re.I)
CONSUMER_BASE = os.environ.get("OOUCH_CONSUMER_BASE", "http://consumer.oouch.trytopwn.test:5000")
AUTH_BASE = os.environ.get("OOUCH_AUTH_BASE", "http://authorization.oouch.trytopwn.test:8000")
USERNAME = os.environ.get("OOUCH_ADMIN_USERNAME", "qtc")
CONSUMER_PASSWORD = os.environ.get("OOUCH_ADMIN_PASSWORD", "qtc-consumer-password")
AUTH_PASSWORD = os.environ.get("OOUCH_AUTH_ADMIN_PASSWORD", "qtc-authorization-password")


def csrf_value(html, field):
    for tag in re.findall(r"<input\b[^>]*>", html, re.I):
        name = re.search(r'\bname=["\']' + re.escape(field) + r'["\']', tag, re.I)
        value = re.search(r'\bvalue=["\']([^"\']+)["\']', tag, re.I)
        if name and value:
            return value.group(1)
    return ""


def login_consumer():
    session = requests.Session()
    page = session.get(CONSUMER_BASE + "/login", timeout=10)
    token = csrf_value(page.text, "csrf_token")
    response = session.post(
        CONSUMER_BASE + "/login",
        data={"username": USERNAME, "password": CONSUMER_PASSWORD, "csrf_token": token},
        timeout=10,
    )
    response.raise_for_status()
    return session


def login_authorization():
    session = requests.Session()
    page = session.get(AUTH_BASE + "/login/", timeout=10)
    token = csrf_value(page.text, "csrfmiddlewaretoken")
    response = session.post(
        AUTH_BASE + "/login/",
        data={"username": USERNAME, "password": AUTH_PASSWORD,
              "csrfmiddlewaretoken": token, "next": "/"},
        headers={"Referer": AUTH_BASE + "/login/"},
        timeout=10,
    )
    response.raise_for_status()
    return session


def visit_message(message, consumer_session, auth_session):
    for url in URL_PATTERN.findall(message):
        parsed = urlsplit(url)
        if parsed.scheme not in ("http", "https"):
            continue
        if parsed.hostname == "authorization.oouch.trytopwn.test":
            session = auth_session
        elif parsed.hostname == "consumer.oouch.trytopwn.test":
            session = consumer_session
        else:
            # External redirect targets receive no local application cookies.
            session = requests.Session()
        try:
            session.get(url, timeout=15, allow_redirects=True)
        except requests.RequestException as exc:
            app.logger.warning("Administrator URL visit failed: %s", exc)


def main():
    consumer_session = login_consumer()
    auth_session = login_authorization()
    while True:
        with app.app_context():
            pending = ContactMessage.query.filter_by(processed_at=None).order_by(ContactMessage.id).all()
            for message in pending:
                visit_message(message.body, consumer_session, auth_session)
                message.processed_at = db.func.now()
                db.session.commit()
        time.sleep(1)


if __name__ == "__main__":
    main()
