#!/usr/bin/env python3
"""Desktop Chromium review of Usage public blog, member and admin UI."""
import os
import subprocess
import shlex
import uuid
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright

TARGET_IP = os.environ["TARGET_IP"]
BASE = os.environ.get("TARGET_URL", "http://usage.trytopwn.test:18080").rstrip("/")
ADMIN_HOST = "admin.usage.trytopwn.test"
errors = []
server_errors = []

def check(condition, message):
    if not condition:
        raise AssertionError(message)
    print("PASS: " + message, flush=True)

def add_host(host):
    command = "printf '%s\\t%s\\n' " + shlex.quote(TARGET_IP) + " " + shlex.quote(host) + " >> /etc/hosts"
    subprocess.run(["sudo", "sh", "-c", command], check=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda response: server_errors.append((response.status, response.url))
            if response.status >= 500 and response.url.startswith(BASE) else None)

    response = page.goto(BASE + "/", wait_until="networkidle")
    check(response and response.status == 200, "public homepage responds successfully")
    check(page.title().startswith("Stories and ideas"), "homepage title is rendered")
    check(page.get_by_role("heading", name="Stories worth reading.").is_visible(),
          "homepage hero and primary content render")
    check(page.get_by_role("navigation", name="Main navigation").get_by_role("link", name="Articles").is_visible(),
          "main navigation is visible")
    check(page.locator(".post-card").count() >= 2, "article cards render from MySQL-backed content")
    check(page.locator("style").count() >= 1, "site stylesheet is delivered inline")

    page.locator(".post-card").get_by_role("link", name="Backups that are actually useful").first.click()
    page.wait_for_url("**/articles/backups-that-are-actually-useful")
    check(page.get_by_role("heading", name="Backups that are actually useful").is_visible(),
          "article detail opens from the homepage")
    check(page.get_by_role("heading", name="Community discussion").is_visible(),
          "article discussion area renders")
    check(page.locator("#discussion").get_by_role("link", name="Sign in", exact=True).is_visible(),
          "anonymous users receive a sign-in path for comments")

    page.goto(BASE + "/", wait_until="networkidle")
    page.locator("#q").fill("backups")
    page.get_by_role("button", name="Search").click()
    page.wait_for_load_state("networkidle")
    check(page.get_by_role("heading", name="Search results").is_visible(),
          "article search updates the page")
    check(page.locator(".post-card").count() == 1, "search filters article cards")
    page.locator("#q").fill("missing-" + uuid.uuid4().hex)
    page.get_by_role("button", name="Search").click()
    page.wait_for_load_state("networkidle")
    check(page.get_by_text("No articles found").is_visible(), "empty search state is understandable")

    email = "browser-" + uuid.uuid4().hex[:12] + "@usage.trytopwn.test"
    password = "BrowserTest!2026"
    page.goto(BASE + "/registration", wait_until="networkidle")
    page.locator('input[name="name"]').fill("Browser Reviewer")
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(password)
    page.locator('input[name="password_confirmation"]').fill(password)
    page.get_by_role("button", name="Create account").click()
    page.wait_for_url("**/login")
    check(page.get_by_text("Your account has been created.").is_visible(),
          "registration gives a visible success message")

    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(password)
    page.get_by_role("button", name="Sign in").click()
    page.wait_for_url("**/dashboard")
    check(page.get_by_role("heading", name="Welcome, Browser Reviewer.").is_visible(),
          "member login opens the account dashboard")
    check(page.get_by_text(email).is_visible(), "dashboard displays the authenticated account")

    page.goto(BASE + "/articles/backups-that-are-actually-useful", wait_until="networkidle")
    comment = "A useful article. <script>alert(1)</script>"
    page.locator("#body").fill(comment)
    page.get_by_role("button", name="Publish comment").click()
    page.wait_for_load_state("networkidle")
    check(page.get_by_role("status").get_by_text("Your comment has been published.").is_visible(),
          "comment submission displays a success state")
    last_comment = page.locator(".comment").last
    check("A useful article." in last_comment.inner_text(), "new comment appears in the discussion")
    check(last_comment.locator("script").count() == 0, "comment HTML is escaped instead of executed")

    page.goto(BASE + "/dashboard", wait_until="networkidle")
    check(page.get_by_role("heading", name="Welcome, Browser Reviewer.").is_visible(),
          "dashboard reflects the newly published comment")
    page.get_by_role("button", name="Sign out").first.click()
    page.wait_for_url("**/login")
    page.goto(BASE + "/dashboard", wait_until="networkidle")
    check(page.url.endswith("/login"), "logout revokes access to the member dashboard")

    page.goto(BASE + "/forget-password", wait_until="networkidle")
    page.locator("#email").fill(email)
    page.get_by_role("button", name="Send recovery email").click()
    page.wait_for_load_state("networkidle")
    check(page.get_by_text("If this address is registered").is_visible(),
          "password recovery gives a registered-account response")
    page.locator("#email").fill("missing-" + uuid.uuid4().hex + "@usage.trytopwn.test")
    page.get_by_role("button", name="Send recovery email").click()
    page.wait_for_load_state("networkidle")
    check(page.get_by_text("Email address does not match").is_visible(),
          "password recovery gives a distinct unknown-account response")

    # The admin vhost must not be preconfigured. Discover it with Host probes,
    # then and only then add its name to the browser runner's hosts file.
    ip_base = "http://" + TARGET_IP
    unknown = page.request.get(ip_base + "/auth/login",
                               headers={"Host": "unknown.usage.trytopwn.test"},
                               max_redirects=0)
    check(unknown.status in (301, 302), "unrecognized Host follows the default-vhost redirect")
    discovered = None
    for prefix in ("portal", "admin", "manage", "dev", "staging", "internal"):
        candidate = prefix + ".usage.trytopwn.test"
        probe = page.request.get(ip_base + "/auth/login", headers={"Host": candidate}, max_redirects=0)
        if probe.status == 200 and 'name="username"' in probe.text():
            discovered = candidate
            break
    check(discovered == ADMIN_HOST, "admin virtual host is discovered through HTTP Host enumeration")
    add_host(discovered)

    admin_page = context.new_page()
    admin_page.on("pageerror", lambda error: errors.append(str(error)))
    admin_response = admin_page.goto("http://" + discovered + "/auth/login", wait_until="networkidle")
    check(admin_response and admin_response.status == 200, "admin sign-in page renders after discovery")
    check(admin_page.locator('input[name="username"]').is_visible()
          and admin_page.locator('input[name="password"]').is_visible(),
          "admin sign-in form exposes username and password fields")
    admin_page.locator('input[name="username"]').fill("admin")
    admin_page.locator('input[name="password"]').fill("password")
    admin_page.get_by_role("button").first.click()
    admin_page.wait_for_load_state("networkidle")
    check(admin_page.url.startswith("http://" + discovered + "/"),
          "admin authentication stays on the discovered virtual host")
    admin_page.goto("http://" + discovered + "/auth/setting", wait_until="networkidle")
    check(admin_page.locator('input[name="avatar"]').count() == 1,
          "admin profile settings expose the avatar field")

    check(not errors, "no uncaught browser JavaScript exceptions")
    check(not server_errors, "no same-origin HTTP 5xx responses during UI review")
    browser.close()

print("PASS: Usage desktop Chromium public/member/admin UI review")
