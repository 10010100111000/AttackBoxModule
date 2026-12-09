#!/usr/bin/env python3
"""Real Chromium review sessions for Guardian lecturer submissions and notices."""
from __future__ import annotations

import os
import time
from urllib.parse import urljoin, urlparse

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

BASE = os.environ["GUARDIAN_BASE_URL"]
LECTURER_USER = os.environ.get("GUARDIAN_LECTURER_USERNAME", "sammy.treat")
LECTURER_PASS = os.environ.get("GUARDIAN_LECTURER_PASSWORD", "SammyLecturer2026!")
ADMIN_USER = os.environ.get("GUARDIAN_ADMIN_USERNAME", "admin")
ADMIN_PASS = os.environ.get("GUARDIAN_ADMIN_PASSWORD", "Admin2026!")
INTERVAL = float(os.environ.get("GUARDIAN_BOT_INTERVAL", "6"))

def login(page, username: str, password: str) -> None:
    page.goto(urljoin(BASE, "/login.php"), wait_until="domcontentloaded", timeout=15000)
    page.locator('input[name="username"]').fill(username)
    page.locator('input[name="password"]').fill(password)
    page.locator('button[type="submit"]').click()
    page.wait_for_load_state("domcontentloaded", timeout=15000)

def review_submissions(browser, seen: set[str]) -> None:
    context = browser.new_context()
    page = context.new_page()
    try:
        login(page, LECTURER_USER, LECTURER_PASS)
        page.goto(urljoin(BASE, "/lecturer/submissions.php"), wait_until="domcontentloaded", timeout=15000)
        links = page.locator('a[data-submission-id][data-review-status="submitted"]').all()
        for link in links:
            submission_id = link.get_attribute("data-submission-id") or ""
            href = link.get_attribute("href") or ""
            if not submission_id or submission_id in seen or not href.startswith("/"):
                continue
            seen.add(submission_id)
            try:
                page.goto(urljoin(BASE, href), wait_until="domcontentloaded", timeout=15000)
                page.wait_for_timeout(1800)
            except PlaywrightTimeout:
                continue
    finally:
        context.close()

def review_notices(browser, seen: set[str]) -> None:
    context = browser.new_context()
    page = context.new_page()
    try:
        login(page, ADMIN_USER, ADMIN_PASS)
        page.goto(urljoin(BASE, "/admin/notices.php"), wait_until="domcontentloaded", timeout=15000)
        links = page.locator("a[data-review-link]").all()
        for link in links:
            notice_id = link.get_attribute("data-notice-id") or ""
            href = link.get_attribute("href") or ""
            if not notice_id or notice_id in seen:
                continue
            parsed = urlparse(href)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                continue
            seen.add(notice_id)
            try:
                page.goto(href, wait_until="domcontentloaded", timeout=12000)
                page.wait_for_timeout(1800)
                page.goto(urljoin(BASE, "/admin/notices.php"), wait_until="domcontentloaded", timeout=12000)
                form = page.locator('form[data-notice-id="' + notice_id + '"]')
                if form.count():
                    form.locator('button[name="approve"]').click()
                    page.wait_for_load_state("domcontentloaded", timeout=10000)
            except PlaywrightTimeout:
                continue
    finally:
        context.close()

def main() -> None:
    seen_submissions: set[str] = set()
    seen_notices: set[str] = set()
    print("[guardian-review] Chromium reviewer started", flush=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-background-networking",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-gpu",
            ],
        )
        try:
            while True:
                try:
                    review_submissions(browser, seen_submissions)
                    review_notices(browser, seen_notices)
                except Exception as exc:
                    print("[guardian-review] cycle error: " + type(exc).__name__, flush=True)
                time.sleep(INTERVAL)
        finally:
            browser.close()

if __name__ == "__main__":
    main()
