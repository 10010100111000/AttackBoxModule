#!/usr/local/bin/python
"""Exercise normal user-facing Consumer and Authorization workflows."""
from html.parser import HTMLParser

import requests

CONSUMER = "http://consumer.oouch.trytopwn.test:5000"
AUTH = "http://authorization.oouch.trytopwn.test:8000"


class Inputs(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self)
        self.items = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "input":
            self.items.append(dict(attrs))


def csrf_value(html, field):
    parser = Inputs()
    parser.feed(html)
    for item in parser.items:
        if item.get("name") == field:
            return item.get("value", "")
    return ""


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    consumer = requests.Session()
    page = consumer.get(CONSUMER + "/register", timeout=10)
    token = csrf_value(page.text, "csrf_token")
    require(page.status_code == 200 and token, "Consumer registration page failed")
    response = consumer.post(
        CONSUMER + "/register",
        data={"username": "normal-check", "email": "normal-check@oouch.test",
              "password": "NormalCheck!2026", "csrf_token": token},
        allow_redirects=False,
        timeout=10,
    )
    require(response.status_code in (302, 303), "Consumer registration failed")
    page = consumer.get(CONSUMER + "/login", timeout=10)
    token = csrf_value(page.text, "csrf_token")
    response = consumer.post(
        CONSUMER + "/login",
        data={"username": "normal-check", "password": "NormalCheck!2026",
              "csrf_token": token},
        allow_redirects=False,
        timeout=10,
    )
    require(response.status_code in (302, 303), "Consumer login failed")

    for path in ("/", "/home", "/about", "/profile", "/oauth", "/contact"):
        page = consumer.get(CONSUMER + path, timeout=10)
        require(page.status_code == 200, "Consumer route failed: " + path)
    consumer_css = consumer.get(CONSUMER + "/static/css/site.css", timeout=10)
    require(consumer_css.status_code == 200, "Consumer stylesheet failed")

    denied = consumer.get(CONSUMER + "/documents", allow_redirects=False, timeout=10)
    require(denied.status_code in (302, 303),
            "ordinary Consumer user unexpectedly accessed administrator documents")

    contact_page = consumer.get(CONSUMER + "/contact", timeout=10)
    token = csrf_value(contact_page.text, "csrf_token")
    response = consumer.post(
        CONSUMER + "/contact",
        data={"csrf_token": token, "textfield": "Normal contact workflow check"},
        allow_redirects=False,
        timeout=10,
    )
    require(response.status_code in (302, 303), "normal Contact message submission failed")

    logout = consumer.get(CONSUMER + "/logout", allow_redirects=False, timeout=10)
    require(logout.status_code in (302, 303), "Consumer logout failed")
    profile = consumer.get(CONSUMER + "/profile", allow_redirects=False, timeout=10)
    require(profile.status_code in (302, 303), "Consumer session survived logout")
    print("PASS: Consumer register/login/home/about/profile/OAuth/contact/documents/logout")

    authorization = requests.Session()
    page = authorization.get(AUTH + "/", timeout=10)
    require(page.status_code == 200, "Authorization home page failed")
    auth_css = authorization.get(AUTH + "/static/site.css", timeout=10)
    require(auth_css.status_code == 200, "Authorization stylesheet failed")
    page = authorization.get(AUTH + "/register/", timeout=10)
    token = csrf_value(page.text, "csrfmiddlewaretoken")
    require(page.status_code == 200 and token, "Authorization registration page failed")
    response = authorization.post(
        AUTH + "/register/",
        data={"username": "normal-auth-check", "email": "normal-auth@oouch.test",
              "password": "NormalAuth!2026", "ssh_host": "normal.example.test",
              "ssh_username": "normal", "csrfmiddlewaretoken": token},
        headers={"Referer": AUTH + "/register/"},
        allow_redirects=False,
        timeout=10,
    )
    require(response.status_code in (302, 303), "Authorization registration failed")

    profile_url = AUTH + "/profile/"
    page = authorization.get(profile_url, timeout=10)
    token = csrf_value(page.text, "csrfmiddlewaretoken")
    require(page.status_code == 200 and token, "Authorization profile page failed")
    response = authorization.post(
        profile_url,
        data={"csrfmiddlewaretoken": token, "first_name": "Normal",
              "last_name": "Check", "email": "normal-auth@oouch.test",
              "ssh_host": "updated.example.test", "ssh_username": "normal"},
        headers={"Referer": profile_url},
        allow_redirects=False,
        timeout=10,
    )
    require(response.status_code == 200, "Authorization profile update failed")

    admin_apps = authorization.get(AUTH + "/oauth/applications/", allow_redirects=False, timeout=10)
    require(admin_apps.status_code == 401,
            "ordinary Authorization user unexpectedly accessed the admin application list")
    developer_apps = authorization.get(AUTH + "/oauth/applications/register/", allow_redirects=False, timeout=10)
    require(developer_apps.status_code == 401,
            "ordinary Authorization user unexpectedly accessed developer application registration")
    logout = authorization.get(AUTH + "/logout/", allow_redirects=False, timeout=10)
    require(logout.status_code in (302, 303), "Authorization logout failed")
    profile = authorization.get(AUTH + "/profile/", allow_redirects=False, timeout=10)
    require(profile.status_code in (302, 303), "Authorization session survived logout")
    print("PASS: Authorization register/profile update/admin-only apps/logout")


if __name__ == "__main__":
    main()
