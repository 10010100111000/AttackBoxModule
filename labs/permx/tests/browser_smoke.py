#!/usr/bin/env python3
"""Desktop Chromium smoke test for the static PermX site and Chamilo campus."""
from __future__ import annotations

import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

HTTP_PORT = int(os.environ.get("PERMX_HTTP_PORT", "18080"))
SITE = f"http://permx.trytopwn.test:{HTTP_PORT}"
WWW = f"http://www.permx.trytopwn.test:{HTTP_PORT}"
LMS = f"http://lms.permx.trytopwn.test:{HTTP_PORT}"
ARTIFACTS = Path(os.environ.get("PERMX_ARTIFACT_DIR", "artifacts"))
ARTIFACTS.mkdir(parents=True, exist_ok=True)

console_errors: list[str] = []
page_errors: list[str] = []

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(
        headless=True,
        args=[
            "--no-sandbox",
            "--host-resolver-rules=MAP permx.trytopwn.test 127.0.0.1, MAP www.permx.trytopwn.test 127.0.0.1, MAP lms.permx.trytopwn.test 127.0.0.1",
        ],
    )
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
    page.on("pageerror", lambda error: page_errors.append(str(error)))

    page.goto(SITE + "/", wait_until="networkidle")
    expect(page).to_have_title("PermX · Practical training for modern teams")
    expect(page.locator("h1")).to_contain_text("Practical skills for people who build, run and protect technology.")
    expect(page.locator(".brand")).to_be_visible()
    expect(page.locator(".site-footer")).to_contain_text("Davis Miller")
    page.screenshot(path=str(ARTIFACTS / "permx-browser-site.png"), full_page=True)

    page.locator(".nav a", has_text="Courses").click()
    page.wait_for_url(SITE + "/courses.html")
    expect(page.locator("h1")).to_contain_text("Choose a practical learning path.")
    expect(page.locator("#web202")).to_contain_text("Web Application Security")

    page.locator(".nav a", has_text="Contact").click()
    page.wait_for_url(SITE + "/contact.html")
    expect(page.locator(".form-note")).to_contain_text("currently offline")
    expect(page.locator("#message")).to_be_disabled()

    page.goto(WWW + "/", wait_until="networkidle")
    expect(page.locator("h1")).to_contain_text("Practical skills for people who build, run and protect technology.")

    page.set_viewport_size({"width": 390, "height": 844})
    page.locator(".nav-toggle").click()
    expect(page.locator("#primary-nav")).to_be_visible()
    expect(page.locator("#primary-nav")).to_have_class("nav open")
    page.set_viewport_size({"width": 1280, "height": 900})

    page.goto(LMS + "/", wait_until="networkidle")
    expect(page).to_have_title("Campus home · PermX Online Campus")
    expect(page.locator("h1")).to_contain_text("Focused learning for modern technology teams.")
    expect(page.locator("text=Network Security Fundamentals").first).to_be_visible()

    page.fill("#username", "student")
    page.fill("#password", "PermX_Student_2026!")
    page.locator("button[type=submit]", has_text="Sign in").click()
    page.wait_for_url("**/index.php")
    expect(page.locator("h1")).to_contain_text("Welcome back, Alex.")
    expect(page.locator("h2", has_text="Enrolled courses")).to_be_visible()

    page.locator(".site-nav a", has_text="Courses").click()
    page.wait_for_url("**/courses.php")
    expect(page.locator("h1")).to_contain_text("Published courses")
    expect(page.locator(".course-card", has_text="Web Application Security")).to_be_visible()
    page.screenshot(path=str(ARTIFACTS / "permx-browser-lms.png"), full_page=True)

    page.locator(".course-card h3 a", has_text="Network Security Fundamentals").click()
    page.wait_for_url("**/course.php?id=*")
    expect(page.locator("h1")).to_contain_text("Network Security Fundamentals")
    expect(page.locator("text=NET101 Syllabus")).to_be_visible()
    expect(page.locator("text=Welcome to Network Security Fundamentals")).to_be_visible()

    page.locator(".site-nav a", has_text="Search").click()
    page.wait_for_url("**/search.php")
    page.fill("input[name=q]", "Network")
    page.locator(".search-row button", has_text="Search").click()
    page.wait_for_url("**/search.php?q=Network")
    expect(page.locator(".course-card", has_text="Network Security Fundamentals")).to_be_visible()

    page.locator(".site-nav a", has_text="Sign out").click()
    page.wait_for_url("**/index.php")
    expect(page.locator("text=You have been signed out.")).to_be_visible()
    expect(page.locator("h2", has_text="Sign in to Chamilo")).to_be_visible()

    context.close()
    browser.close()

if page_errors:
    raise SystemExit(f"Browser page errors: {page_errors}")
if console_errors:
    raise SystemExit(f"Browser console errors: {console_errors}")

print("PASS: Desktop Chromium verified static site navigation/mobile menu and LMS login, courses, detail, search and logout.")
