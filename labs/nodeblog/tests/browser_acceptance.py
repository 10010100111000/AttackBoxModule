#!/usr/bin/env python3
import os
import socket
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

target = urlsplit(os.environ.get("TARGET_URL", "http://nodeblog-target:5000"))
ip = socket.gethostbyname(target.hostname)
base = f"{target.scheme}://{ip}:{target.port or 5000}"
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    try:
        response = page.goto(base + "/", wait_until="networkidle")
        assert response and response.status == 200
        assert page.get_by_role("heading", name="Blog Articles").is_visible()
        assert page.get_by_text("UHC Qualifiers", exact=True).is_visible()
        assert not page.get_by_text("Staff Notes", exact=True).count()
        assert page.get_by_role("link", name="Login", exact=True).is_visible()
        page.get_by_role("link", name="Login", exact=True).click()
        page.get_by_label("Username").fill("admin")
        page.get_by_label("Password").fill("IppsecSaysPleaseSubscribe")
        page.get_by_role("button", name="Login", exact=True).click()
        page.wait_for_url(base + "/")
        assert page.get_by_role("link", name="New Article", exact=True).is_visible()
        page.get_by_role("link", name="New Article", exact=True).click()
        page.get_by_label("Title").fill("Browser Draft")
        page.get_by_label("Description").fill("Normal article workflow")
        page.get_by_label("Markdown").fill("Created in Chromium")
        page.get_by_role("button", name="Save Article", exact=True).click()
        page.wait_for_url(lambda url: "/articles/" in url and not url.endswith(("/new", "/xml", "/edit")))
        assert page.get_by_role("heading", name="Browser Draft").is_visible()
        page.get_by_role("link", name="Edit", exact=True).click()
        page.get_by_label("Title").fill("Browser Draft Updated")
        page.get_by_role("button", name="Save Changes", exact=True).click()
        page.wait_for_url(lambda url: "/articles/" in url and not url.endswith(("/new", "/xml", "/edit")))
        assert page.get_by_role("heading", name="Browser Draft Updated").is_visible()
        page.goto(base + "/", wait_until="networkidle")
        with page.expect_response(lambda r: r.url.endswith("/articles/xml") and r.request.method == "POST"):
            page.locator("#article-upload").set_input_files({
                "name": "draft.xml", "mimeType": "application/xml",
                "buffer": b"<post><title>XML Draft</title><description>Imported</description><markdown>Body</markdown></post>"
            })
        assert page.get_by_label("Title").input_value() == "XML Draft"
        page.get_by_role("button", name="Save Article", exact=True).click()
        page.wait_for_url(lambda url: "/articles/" in url and not url.endswith(("/new", "/xml", "/edit")))
        assert page.get_by_role("heading", name="XML Draft").is_visible()
        page.once("dialog", lambda dialog: dialog.accept())
        page.get_by_role("button", name="Delete", exact=True).click()
        page.wait_for_url(base + "/")
        assert not page.get_by_text("XML Draft", exact=True).count()
        page.get_by_role("button", name="Log out", exact=True).click()
        page.wait_for_url(base + "/")
        page.goto(base + "/articles/new")
        assert page.url.endswith("/login")
        assert not errors, errors
        print("PASS: NodeBlog desktop Chromium public browsing, login, create/edit, XML upload, delete, logout and guest gates")
    finally:
        browser.close()
