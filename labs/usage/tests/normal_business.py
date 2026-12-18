#!/usr/bin/env python3
"""Real HTTP-only normal business acceptance: not an exploit or Flag test."""
import http.cookiejar
import os
import http.client
import re
import socket
import uuid
import urllib.error
import urllib.parse
import urllib.request

BASE = "http://usage.trytopwn.test"
TARGET_IP = os.environ.get("TARGET_IP")
if not TARGET_IP:
    raise RuntimeError("TARGET_IP must be supplied by the isolated E2E runner")
with open("/etc/hosts", "a", encoding="utf-8") as hosts:
    hosts.write("\n" + TARGET_IP + "\tusage.trytopwn.test\n")
assert socket.gethostbyname("usage.trytopwn.test") == TARGET_IP


def client():
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def request(browser, path, fields=None):
    data = urllib.parse.urlencode(fields).encode() if fields is not None else None
    req = urllib.request.Request(
        BASE + path, data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"} if data is not None else {}
    )
    try:
        with browser.open(req, timeout=25) as response:
            return response.status, response.read().decode("utf-8", "replace"), response.geturl()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode("utf-8", "replace"), error.geturl()


def csrf(html):
    result = re.search(r'name="_token"\s+value="([^"]+)"', html)
    assert result, "Laravel CSRF token was not rendered"
    return result.group(1)


def main():
    # Requests made by IP/unconfigured Host must return to the project's lab
    # hostname while preserving the request path and query string.
    connection = http.client.HTTPConnection(TARGET_IP, timeout=20)
    connection.request("GET", "/?q=backups")
    response = connection.getresponse()
    assert response.status == 301
    assert response.getheader("Location") == BASE + "/?q=backups"
    response.read()
    connection.close()
    print("PASS: literal target IP:80 redirects to the mapped public vhost and preserves the request path", flush=True)

    guest = client()
    status, home, _ = request(guest, "/")
    assert status == 200 and "Latest articles" in home and "Backups that are actually useful" in home
    assert "admin.usage.trytopwn.test" not in home, "Public navigation must not directly disclose the admin vhost"
    status, filtered, _ = request(guest, "/?q=backups")
    assert status == 200 and "Backups that are actually useful" in filtered
    assert "Finding time for deep work" not in filtered
    status, empty, _ = request(guest, "/?q=" + uuid.uuid4().hex)
    assert status == 200 and "No articles found" in empty
    slug = "backups-that-are-actually-useful"
    status, article, _ = request(guest, "/articles/" + slug)
    assert status == 200 and "Creating a backup" in article and "Community discussion" in article
    status, _, _ = request(guest, "/articles/not-found-" + uuid.uuid4().hex)
    assert status == 404, "Unknown article should be a genuine 404"
    print("PASS: MySQL article list, full content, search and public navigation", flush=True)

    status, register, _ = request(guest, "/registration")
    assert status == 200
    email = "daily-" + uuid.uuid4().hex[:12] + "@usage.trytopwn.test"
    password = "DailyBlogs2026!Good"
    status, created, dest = request(guest, "/registration", {
        "_token": csrf(register), "name": "Blog Tester",
        "email": email, "password": password, "password_confirmation": password
    })
    assert status == 200 and dest.endswith("/login") and "account has been created" in created
    status, login, _ = request(guest, "/login")
    status, dashboard, dest = request(guest, "/login", {
        "_token": csrf(login), "email": email, "password": password
    })
    assert status == 200 and dest.endswith("/dashboard")
    assert urllib.parse.urlsplit(dest).netloc == urllib.parse.urlsplit(BASE).netloc
    assert "Welcome, Blog Tester." in dashboard and email in dashboard
    assert "You have not commented yet" in dashboard
    print("PASS: genuine user registration, login and member session dashboard", flush=True)

    status, article, _ = request(guest, "/articles/" + slug)
    comment = "A helpful post about restores. <script>alert(1)</script>"
    status, posted, dest = request(guest, "/articles/" + slug + "/comments", {
        "_token": csrf(article), "body": comment
    })
    assert status == 200 and dest.endswith("/articles/" + slug)
    assert "Your comment has been published." in posted
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in posted
    assert "<script>alert(1)</script>" not in posted
    visitor = client()
    status, public, _ = request(visitor, "/articles/" + slug)
    assert status == 200 and "Blog Tester" in public
    assert "A helpful post about restores." in public
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in public
    status, dashboard, _ = request(guest, "/dashboard")
    assert status == 200 and "A helpful post about restores." in dashboard
    print("PASS: real MySQL comments persist across visitors, escape HTML and update account history", flush=True)

    status, forgot, _ = request(visitor, "/forget-password")
    assert status == 200
    token = csrf(forgot)
    status, true_case, _ = request(visitor, "/forget-password", {"_token": token, "email": email})
    status2, false_case, _ = request(visitor, "/forget-password", {
        "_token": token, "email": "missing-" + uuid.uuid4().hex + "@usage.trytopwn.test"
    })
    assert status == status2 == 200
    assert "If this address is registered" in true_case
    assert "Email address does not match" in false_case
    print("PASS: original password-recovery true/false response contract intact", flush=True)

    status, dashboard, _ = request(guest, "/dashboard")
    status, logged_out, dest = request(guest, "/logout", {"_token": csrf(dashboard)})
    assert status == 200 and dest.endswith("/login")
    status, denied, dest = request(guest, "/dashboard")
    assert status == 200 and dest.endswith("/login") and "Welcome, Blog Tester." not in denied
    assert urllib.parse.urlsplit(dest).netloc == urllib.parse.urlsplit(BASE).netloc
    print("PASS: Laravel logout revokes the actual member session", flush=True)
    print("Usage normal business acceptance: PASS", flush=True)


if __name__ == "__main__":
    main()
