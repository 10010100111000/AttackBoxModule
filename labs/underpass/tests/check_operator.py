#!/usr/bin/env python3
"""Smoke-check the genuine daloRADIUS 2.2 beta operator workflow without modifying upstream."""
from __future__ import annotations
import ipaddress
import os
import secrets
import socket
from urllib.parse import urlsplit
from http.cookiejar import CookieJar
from html.parser import HTMLParser
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPCookieProcessor

TARGET_URL = os.environ.get("TARGET_URL", "http://127.0.0.1")
ipaddress.ip_address(urlsplit(TARGET_URL).hostname or "")
BASE = TARGET_URL + "/daloradius/app/operators/"

class Token(HTMLParser):
    def __init__(self):
        super().__init__()
        self.value = None
    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if tag == "input" and props.get("name") == "csrf_token":
            self.value = props.get("value")

def new_session():
    return build_opener(HTTPCookieProcessor(CookieJar()))

def load_login(client):
    reply = client.open(BASE + "login.php", timeout=8)
    text = reply.read().decode("utf-8", "replace")
    if "daloRADIUS :: Login" not in text or 'name="operator_user"' not in text:
        raise AssertionError("original upstream operator login did not render")
    parser = Token()
    parser.feed(text)
    if not parser.value:
        raise AssertionError("missing original login CSRF token")
    return parser.value

def authenticate(client, name, password):
    token = load_login(client)
    data = urlencode({"operator_user": name, "operator_pass": password,
                      "csrf_token": token, "location": "default"}).encode()
    reply = client.open(BASE + "dologin.php", data, timeout=8)
    return reply.url, reply.read().decode("utf-8", "replace")

def main():
    client = new_session()
    css = client.open(BASE + "static/css/bootstrap.min.css", timeout=8)
    if css.status != 200 or len(css.read()) < 10000:
        raise AssertionError("upstream Bootstrap CSS assets are missing")
    print("PASS: native login page and bundled CSS")

    wrong = new_session()
    wrong_url, wrong_text = authenticate(wrong, "administrator", "wrong-password-ttp")
    if "login.php" not in wrong_url or "daloRADIUS :: Login" not in wrong_text:
        raise AssertionError("invalid operator credentials were accepted")
    print("PASS: wrong operator credentials rejected")

    good = new_session()
    url, html = authenticate(good, "administrator", "radius")
    if "home-main.php" not in url or "daloRADIUS :: Login" in html:
        raise AssertionError(f"real operator session did not authenticate: redirect={url}, body={html[:150]!r}")
    user_page = good.open(BASE + "mng-list-all.php", timeout=8).read().decode("utf-8", "replace")
    if "svcMosh" not in user_page:
        raise AssertionError(f"RADIUS user missing from authenticated application view: {user_page[-4500:]!r}")
    print("PASS: native operator dashboard and RADIUS user listing")
    if "maria.chen" not in user_page or "oliver.reed" not in user_page:
        raise AssertionError("authentic operator listing lacks normal subscriber records")
    print("PASS: real operator UI displays multiple subscriber accounts")

    if "412DD4759978ACFCC81DEAB01B382403" not in user_page:
        raise AssertionError("RADIUS MD5 field is not visible in the actual user listing")
    detail = good.open(BASE + "mng-edit.php?username=svcMosh", timeout=10)
    detail_html = detail.read().decode("utf-8", "replace")
    if detail.status != 200 or "svcMosh" not in detail_html or "</html>" not in detail_html.lower():
        raise AssertionError("native RADIUS account edit/detail view is incomplete")
    print("PASS: real MD5 field and complete native account detail page")

    visitor = new_session()
    anonymous = visitor.open(BASE + "mng-list-all.php", timeout=10)
    anonymous_html = anonymous.read().decode("utf-8", "replace")
    if "svcMosh" in anonymous_html or "daloRADIUS :: Login" not in anonymous_html:
        raise AssertionError("unauthenticated operator listing exposed account data")
    print("PASS: unauthenticated visitors cannot directly read operator account listing")

    for page in ("mng-main.php", "mng-new.php", "rep-main.php"):
        result = good.open(BASE + page, timeout=10)
        rendered = result.read().decode("utf-8", "replace")
        if result.status != 200 or "</html>" not in rendered.lower():
            raise AssertionError(f"Original feature page did not render completely: {page}")
    print("PASS: original management and reporting pages")
    base_url = os.environ.get("TARGET_URL", "http://127.0.0.1")
    portal = client.open(base_url + "/daloradius/app/users/login.php", timeout=10)
    portal_html = portal.read().decode("utf-8", "replace")
    if portal.status != 200 or 'name="login_user"' not in portal_html or "</html>" not in portal_html.lower():
        raise AssertionError("original end-user portal login failed to render")
    print("PASS: native end-user login page")


    # Exercise actual native daloRADIUS management forms, not just direct SQL.
    # A disposable user is created, edited, listed and removed through HTTP.
    test_user = "ttp-ci-" + secrets.token_hex(4)
    new_page = good.open(BASE + "mng-new.php", timeout=10).read().decode("utf-8", "replace")
    new_token = Token()
    new_token.feed(new_page)
    if not new_token.value:
        raise AssertionError("native create-user form has no CSRF token")

    create_data = urlencode({
        "csrf_token": new_token.value,
        "authType": "userAuth",
        "username": test_user,
        "password": "TtpCi-Disposable-Password-2026",
        "passwordType": "Cleartext-Password",
        "firstname": "CI",
        "lastname": "Disposable",
        "email": "underpass-ci@example.test",
        "department": "Quality Assurance",
        "company": "TryToPwn",
        "submit": "Apply",
    }).encode()
    try:
        created_response = good.open(BASE + "mng-new.php", create_data, timeout=12)
        created_html = created_response.read().decode("utf-8", "replace")
        if test_user not in created_html or "Inserted new" not in created_html:
            raise AssertionError("native create-user form did not report the created account")
        listing = good.open(BASE + "mng-list-all.php", timeout=10).read().decode("utf-8", "replace")
        if test_user not in listing or "CI Disposable" not in listing:
            raise AssertionError("created account is not visible in the real RADIUS user listing")

        edit_url = BASE + "mng-edit.php?username=" + test_user
        edit_page = good.open(edit_url, timeout=10).read().decode("utf-8", "replace")
        edit_token = Token()
        edit_token.feed(edit_page)
        if not edit_token.value:
            raise AssertionError("native edit-user form has no CSRF token")
        update_data = urlencode({
            "csrf_token": edit_token.value,
            "username": test_user,
            "firstname": "CI Edited",
            "lastname": "Member",
            "email": "underpass-edited@example.test",
            "department": "Integration Testing",
            "company": "TryToPwn",
            "submit": "Apply",
        }).encode()
        edited_response = good.open(edit_url, update_data, timeout=12)
        edited_html = edited_response.read().decode("utf-8", "replace")
        if "Successfully updated user" not in edited_html:
            raise AssertionError("native edit-user form did not confirm the update")
        detail = good.open(edit_url, timeout=10).read().decode("utf-8", "replace")
        if "CI Edited" not in detail or "underpass-edited@example.test" not in detail:
            raise AssertionError("native edit-user form did not persist user-info changes")
        print("PASS: native daloRADIUS create and edit forms persist a disposable subscriber", flush=True)
    finally:
        # Remove the disposable account through the genuine operator delete form.
        delete_page = good.open(BASE + "mng-del.php", timeout=10).read().decode("utf-8", "replace")
        delete_token = Token()
        delete_token.feed(delete_page)
        if not delete_token.value:
            raise AssertionError("native delete-user form has no CSRF token")
        delete_data = urlencode([
            ("csrf_token", delete_token.value),
            ("username[]", test_user),
            ("delradacct", "no"),
            ("submit", "Apply"),
        ]).encode()
        good.open(BASE + "mng-del.php", delete_data, timeout=12).read()
        listing_after_delete = good.open(BASE + "mng-list-all.php", timeout=10).read().decode("utf-8", "replace")
        if test_user in listing_after_delete:
            raise AssertionError("native delete-user form left the disposable subscriber behind")
        print("PASS: native daloRADIUS delete form removes the disposable subscriber", flush=True)





    host = urlsplit(os.environ.get("TARGET_URL", "http://127.0.0.1")).hostname
    with socket.create_connection((host, 22), timeout=8) as ssh:
        ssh.settimeout(8)
        banner = ssh.recv(256)
        if not banner.startswith(b"SSH-2.0-OpenSSH"):
            raise AssertionError(f"unexpected remote SSH banner: {banner!r}")
    print("PASS: native OpenSSH protocol greeting from isolated network client")

if __name__ == "__main__":
    main()
