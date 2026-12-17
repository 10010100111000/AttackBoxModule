#!/usr/bin/env python3
"""管理员内容审阅 Bot：真实 headless Chromium，以管理员身份打开审阅链接。

The bot logs in through the real login page with the per-instance admin
password shared via a group-restricted file, visits only same-site paths
taken from the review queue, then marks the request completed through the
admin API from inside the browser session. It never reads the Flag or the
database directly.
"""
import asyncio
import json
import os
import shutil
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit

from pyppeteer import launch

BASE = os.environ.get("DOM_XSS_BASE", "http://127.0.0.1:8080")
QUEUE = Path(os.environ.get("DOM_XSS_QUEUE_DIR", "/run/dom-xss/queue"))
SHARED = Path(os.environ.get("DOM_XSS_SHARED_DIR", "/run/dom-xss/shared"))
PROFILES = Path(os.environ.get("DOM_XSS_PROFILE_DIR", "/run/dom-xss/profiles"))
READY = PROFILES / "bot.ready"
CHROMIUM = os.environ.get("CHROMIUM_PATH", "/usr/bin/chromium-headless-shell")


def local_path(raw):
    if not isinstance(raw, str) or len(raw) > 2000:
        raise ValueError("invalid review url")
    parts = urlsplit(raw)
    path = parts.path or "/"
    if parts.scheme or parts.netloc or not path.startswith("/") or path.startswith("//"):
        raise ValueError("review url must be a same-site path")
    if any(ord(ch) < 32 for ch in raw):
        raise ValueError("control character in review url")
    return path + (("?" + parts.query) if parts.query else "") + \
        (("#" + parts.fragment) if parts.fragment else "")


async def review(review_id, path, password, profile):
    browser = await launch(
        executablePath=CHROMIUM, headless=True, autoClose=False,
        userDataDir=profile,
        args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu",
              "--disable-background-networking", "--disable-extensions",
              "--no-first-run"],
        handleSIGINT=False, handleSIGTERM=False, handleSIGHUP=False)
    try:
        page = await browser.newPage()
        page.setDefaultNavigationTimeout(20000)
        await page.goto(BASE + "/login", waitUntil="domcontentloaded")
        await page.type('input[name="username"]', "admin")
        await page.type('input[name="password"]', password)
        await asyncio.gather(
            page.waitForNavigation(waitUntil="domcontentloaded", timeout=20000),
            page.querySelectorEval('input[name="password"]',
                                   "(el) => el.form.requestSubmit()"))
        proof = await page.goto(BASE + "/admin", waitUntil="domcontentloaded")
        if proof is None or proof.status != 200:
            raise RuntimeError("admin login failed")
        me = await page.evaluate(
            "() => fetch('/api/me').then(r => r.json())")
        if not me.get("user") or me["user"].get("role") != "admin":
            raise RuntimeError("admin session not established")
        # Visit the submitted help-center link as the administrator.
        try:
            await page.goto(BASE + path, waitUntil="domcontentloaded", timeout=20000)
        except Exception as exc:
            if "Timeout" not in type(exc).__name__:
                raise
        await asyncio.sleep(6)
        await page.evaluate(
            """(reviewId) => fetch('/api/me').then(r => r.json()).then(me =>
                 fetch('/api/admin/review-requests/' + reviewId + '/complete', {
                   method: 'POST',
                   headers: {'Content-Type': 'application/json',
                             'X-CSRF-Token': me.csrf},
                   body: '{}'}))""",
            review_id)
    finally:
        await browser.close()


def main():
    QUEUE.mkdir(parents=True, exist_ok=True)
    PROFILES.mkdir(parents=True, exist_ok=True)
    READY.touch(exist_ok=True)
    print("[dom-xss-admin] review browser ready", flush=True)
    while True:
        READY.touch(exist_ok=True)
        for item in sorted(QUEUE.glob("review-*.json")):
            claimed = item.with_suffix(".processing")
            try:
                item.replace(claimed)
            except OSError:
                continue
            try:
                job = json.loads(claimed.read_text(encoding="utf-8"))
                password = (SHARED / "admin-password").read_text(encoding="utf-8").strip()
                profile = tempfile.mkdtemp(prefix="review-", dir=str(PROFILES))
                try:
                    asyncio.run(review(int(job["review_id"]),
                                       local_path(job["url"]), password, profile))
                    print("[dom-xss-admin] review completed", flush=True)
                finally:
                    shutil.rmtree(profile, ignore_errors=True)
            except Exception as exc:
                print("[dom-xss-admin] review failed: " + type(exc).__name__, flush=True)
            finally:
                claimed.unlink(missing_ok=True)
        time.sleep(1)


if __name__ == "__main__":
    main()
