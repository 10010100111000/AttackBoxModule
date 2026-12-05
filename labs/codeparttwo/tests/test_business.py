#!/usr/bin/env python3
"""Black-box normal-business and persistence checks for CodePartTwo."""
import io
import os
import re
import zipfile
import requests

BASE = os.environ.get("TARGET_URL", "http://codeparttwo:8000").rstrip("/")
USERNAME = "codeparttwo-business-ci"
PASSWORD = "Business-CI-Password-2026"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def register_if_needed(session, username):
    response = session.post(
        BASE + "/register",
        data={"username": username, "password": PASSWORD},
        allow_redirects=False,
        timeout=10,
    )
    if response.status_code == 302:
        return
    require(response.status_code == 200, "registration returned an unexpected status")
    require("already registered" in response.text, "registration failed for an unexpected reason")


def main():
    anonymous = requests.Session()
    home = anonymous.get(BASE + "/", timeout=10)
    require(home.status_code == 200 and "CodePartTwo" in home.text, "landing page unavailable")
    require("Reviews" not in home.text, "Reviews should remain limited to the logged-in navigation")
    landing = home.text.split("</section>", 1)[0]
    require("/download" not in landing, "source archive should not be a primary hero action")
    require("/download" in home.text, "the real source archive must remain reachable")
    require("collaborating with a team" not in home.text.lower(), "landing copy must not promise unsupported collaboration")
    require("googleapis.com" not in home.text, "landing page must not depend on remote font CDN")
    login_page = anonymous.get(BASE + "/login", timeout=10)
    require(login_page.status_code == 200 and 'action="/login"' in login_page.text, "login form unavailable")
    require('href="/register"' in login_page.text, "login-to-register navigation unavailable")
    register_page = anonymous.get(BASE + "/register", timeout=10)
    require(register_page.status_code == 200 and 'action="/register"' in register_page.text, "registration form unavailable")
    require('href="/login"' in register_page.text, "register-to-login navigation unavailable")
    css_response = anonymous.get(BASE + "/static/css/styles.css", timeout=10)
    js_response = anonymous.get(BASE + "/static/js/script.js", timeout=10)
    require(css_response.status_code == 200 and "body" in css_response.text, "local stylesheet unavailable")
    require(js_response.status_code == 200 and ".code-link" in js_response.text, "saved-code load handler unavailable")
    require('editor.value = button.getAttribute("data-code")' in js_response.text, "saved-code load action is not wired")
    require("editor.focus()" in js_response.text, "loading a saved snippet should return focus to the editor")
    for selector in (".landing", ".about-section", ".open-source-section", ".feature-grid", ".dashboard-card", ".auth-card", ".empty-state"):
        require(selector in css_response.text, f"missing page layout style: {selector}")

    download = anonymous.get(BASE + "/download", timeout=10)
    require(download.status_code == 200, "source download failed")
    archive = zipfile.ZipFile(io.BytesIO(download.content))
    names = set(archive.namelist())
    require("app/app.py" in names, "source ZIP missing app.py")
    require("app/requirements.txt" in names, "source ZIP missing requirements")
    requirements = archive.read("app/requirements.txt").decode()
    require("js2py==0.74" in requirements, "source ZIP does not disclose the pinned interpreter dependency")
    require("app/instance/users.db" in names, "source ZIP missing empty instance DB")
    require(len(archive.read("app/instance/users.db")) == 0, "source ZIP leaked the live seeded database")
    require(b"649c9d65a206a75f5abe509fe128bce5" not in download.content, "source ZIP leaked the live Marco verifier")

    dashboard = anonymous.get(BASE + "/dashboard", allow_redirects=False, timeout=10)
    require(dashboard.status_code == 302 and "/login" in dashboard.headers.get("Location", ""), "Dashboard must require login")
    unauth_save = anonymous.post(BASE + "/save_code", json={"code": "1+1"}, timeout=10)
    require(unauth_save.status_code == 401, "Save Code must require login")
    unauth_run = anonymous.post(BASE + "/run_code", json={"code": "40 + 2"}, timeout=10)
    require(unauth_run.status_code == 200 and unauth_run.json().get("result") == 42, "original unauthenticated run endpoint must execute real js2py")
    zero = anonymous.post(BASE + "/run_code", json={"code": "0"}, timeout=10)
    require(zero.status_code == 200 and zero.json().get("result") == 0, "valid falsey JavaScript result was not preserved")

    session = requests.Session()
    register_if_needed(session, USERNAME)
    bad_login = session.post(BASE + "/login", data={"username": USERNAME, "password": "wrong"}, timeout=10)
    require(bad_login.status_code == 200 and "Invalid credentials" in bad_login.text, "invalid login feedback missing")
    login = session.post(
        BASE + "/login",
        data={"username": USERNAME, "password": PASSWORD},
        allow_redirects=False,
        timeout=10,
    )
    require(login.status_code == 302 and "/dashboard" in login.headers.get("Location", ""), "login failed")
    page = session.get(BASE + "/dashboard", timeout=10)
    require(page.status_code == 200 and 'id="codeEditor"' in page.text, "dashboard/editor unavailable")
    require('href="#"' in page.text, "saved-code loading should retain its in-page anchor")
    require('class="code-list"' in page.text, "saved-code list unavailable")
    logged_in_home = session.get(BASE + "/", timeout=10)
    require('href="#"' in logged_in_home.text and ">Reviews</a>" in logged_in_home.text, "Reviews placeholder navigation should remain visible for logged-in users")
    persistence_marker = "var persistenceMarker = 2026;"
    if os.environ.get("EXPECT_PERSISTED") == "1":
        require(persistence_marker in page.text, "saved snippets did not survive a container restart")
    elif persistence_marker not in page.text:
        marker_save = session.post(BASE + "/save_code", json={"code": persistence_marker}, timeout=10)
        require(marker_save.status_code == 200, "could not create persistence marker")

    code = "var answer = 40; answer + 2;"
    saved = session.post(BASE + "/save_code", json={"code": code}, timeout=10)
    require(saved.status_code == 200 and saved.json().get("message"), "save code failed")
    page = session.get(BASE + "/dashboard", timeout=10)
    require(code in page.text, "saved snippet was not rendered for its owner")
    require("delete-code-btn" in page.text, "saved snippet delete control missing")
    require('href="#"' in page.text, "saved-code loading anchor is missing")
    require('event.preventDefault()' in js_response.text, "saved-code anchor must not navigate away from the Dashboard")
    match = re.search(r'data-code-id="([0-9]+)"', page.text)
    require(match is not None, "saved snippet ID missing")
    snippet_id = match.group(1)

    other = requests.Session()
    register_if_needed(other, USERNAME + "-other")
    other_login = other.post(
        BASE + "/login",
        data={"username": USERNAME + "-other", "password": PASSWORD},
        allow_redirects=False,
        timeout=10,
    )
    require(other_login.status_code == 302, "second account login failed")
    empty_page = other.get(BASE + "/dashboard", timeout=10)
    require("empty-state" in empty_page.text, "empty saved-code state is missing")
    other_save = other.post(BASE + "/save_code", json={"code": "99;"}, timeout=10)
    require(other_save.status_code == 200, "second account could not save its own snippet")
    owner_page = session.get(BASE + "/dashboard", timeout=10)
    require("99;" not in owner_page.text, "one account can see another account's saved code")
    other_page = other.get(BASE + "/dashboard", timeout=10)
    require("empty-state" not in other_page.text, "saved snippet list still shows the empty state")
    require("delete-code-btn" in other_page.text, "second account delete control missing")
    require('class="code-link"' in other_page.text, "saved-code load control missing")
    other_match = re.search(r'data-code-id="([0-9]+)"', other_page.text)
    require(other_match is not None, "second account snippet ID missing")
    other_id = other_match.group(1)
    denied = session.post(BASE + "/delete_code/" + other_id, timeout=10)
    require(denied.status_code == 404, "user could delete another account's snippet")
    other_cleanup = other.post(BASE + "/delete_code/" + other_id, timeout=10)
    require(other_cleanup.status_code == 200, "second account could not delete its own snippet")

    deleted = session.post(BASE + "/delete_code/" + snippet_id, timeout=10)
    require(deleted.status_code == 200, "owner could not delete their own snippet")
    session.get(BASE + "/logout", timeout=10)
    after_logout = session.get(BASE + "/dashboard", allow_redirects=False, timeout=10)
    require(after_logout.status_code == 302, "logout did not clear the session")

    print("CodePartTwo normal-business, access-control, source-download and js2py smoke checks passed")


if __name__ == "__main__":
    main()
