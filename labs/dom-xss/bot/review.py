#!/usr/bin/env python3
"""管理员内容审阅 Bot：真实 headless Chromium，以管理员身份打开审阅链接。

This bot is baked into the same Docker image as the helpdesk app and is
started automatically by scripts/start.sh when the container starts; no
human clicks anything. Players only submit a same-site link over HTTP --
the bot logs in through the real login page with the per-instance admin
password shared via a group-restricted file, visits only same-site paths
taken from the review queue, then marks the request completed through the
admin API from inside the browser session. It never reads the Flag or the
database directly. The container healthcheck requires the bot.ready file,
which is only written after a real administrator login self-check passes.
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
MAX_ATTEMPTS = 3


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


async def launch_browser(profile):
    return await launch(
        executablePath=CHROMIUM, headless=True, autoClose=False,
        userDataDir=profile,
        args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu",
              "--disable-background-networking", "--disable-extensions",
              "--no-first-run"],
        handleSIGINT=False, handleSIGTERM=False, handleSIGHUP=False)


async def login_admin(page, password):
    """Log in through the real login page and prove the admin session."""
    page.setDefaultNavigationTimeout(20000)
    await page.goto(BASE + "/login", waitUntil="domcontentloaded")
    await page.waitForSelector('input[name="username"]', timeout=10000)
    # Log in through the real login API from inside the browser so the
    # session cookie is established in this Chromium profile. (Driving
    # the form raced the page's async init in the container and could
    # submit before the submit handler was bound.)
    result = await page.evaluate(
        """(password) => fetch('/api/login', {
             method: 'POST',
             headers: {'Content-Type': 'application/json'},
             body: JSON.stringify({username: 'admin', password})})
           .then(async r => ({status: r.status, body: await r.json()}))""",
        password)
    if result.get("status") != 200 or \
            result.get("body", {}).get("user", {}).get("role") != "admin":
        raise RuntimeError("admin login failed")
    proof = await page.goto(BASE + "/admin", waitUntil="domcontentloaded")
    if proof is None or proof.status != 200:
        raise RuntimeError("admin login failed")
    me = await page.evaluate("() => fetch('/api/me').then(r => r.json())")
    if not me.get("user") or me["user"].get("role") != "admin":
        raise RuntimeError("admin session not established")


async def startup_check(password):
    """Prove Chromium launches and the admin login works before ready."""
    profile = tempfile.mkdtemp(prefix="startup-", dir=str(PROFILES))
    browser = await launch_browser(profile)
    try:
        page = await browser.newPage()
        await login_admin(page, password)
    finally:
        await browser.close()
        shutil.rmtree(profile, ignore_errors=True)


async def review(review_id, path, password, profile):
    browser = await launch_browser(profile)
    try:
        page = await browser.newPage()
        await login_admin(page, password)
        # Visit the submitted help-center link as the administrator. This
        # is the click a human administrator would otherwise make.
        try:
            await page.goto(BASE + path, waitUntil="domcontentloaded", timeout=20000)
        except Exception as exc:
            if "Timeout" not in type(exc).__name__:
                raise
        await asyncio.sleep(6)
        # A payload may have navigated the page away; return to the
        # helpdesk origin before marking the request completed.
        if not page.url.startswith(BASE):
            await page.goto(BASE + "/admin", waitUntil="domcontentloaded")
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


def read_password():
    return (SHARED / "admin-password").read_text(encoding="utf-8").strip()


def main():
    QUEUE.mkdir(parents=True, exist_ok=True)
    PROFILES.mkdir(parents=True, exist_ok=True)
    READY.unlink(missing_ok=True)
    # Automatic startup self-check: only advertise readiness (healthcheck)
    # after Chromium + real administrator login have actually worked.
    for attempt in range(1, 31):
        try:
            asyncio.run(startup_check(read_password()))
            break
        except Exception as exc:
            print("[dom-xss-admin] startup check failed (attempt "
                  f"{attempt}): {type(exc).__name__}: {exc}"[:300], flush=True)
            if attempt == 30:
                raise
            time.sleep(2)
    READY.touch(exist_ok=True)
    print("[dom-xss-admin] review browser ready (admin login verified)",
          flush=True)
    while True:
        READY.touch(exist_ok=True)
        for item in sorted(QUEUE.glob("review-*.json")):
            claimed = item.with_suffix(".processing")
            try:
                item.replace(claimed)
            except OSError:
                continue
            job = None
            try:
                job = json.loads(claimed.read_text(encoding="utf-8"))
                profile = tempfile.mkdtemp(prefix="review-", dir=str(PROFILES))
                try:
                    asyncio.run(review(int(job["review_id"]),
                                       local_path(job["url"]),
                                       read_password(), profile))
                    print("[dom-xss-admin] review completed", flush=True)
                finally:
                    shutil.rmtree(profile, ignore_errors=True)
            except Exception as exc:
                attempts = int(job.get("attempts", 0)) + 1 if job else MAX_ATTEMPTS
                print("[dom-xss-admin] review failed: "
                      f"{type(exc).__name__}: {exc}"[:300]
                      + f" (attempt {attempts})", flush=True)
                if job and attempts < MAX_ATTEMPTS:
                    job["attempts"] = attempts
                    retry = QUEUE / f"review-{int(job['review_id'])}.json"
                    tmp = QUEUE / f".review-{int(job['review_id'])}.retry"
                    tmp.write_text(json.dumps(job), encoding="utf-8")
                    os.chmod(tmp, 0o640)
                    tmp.replace(retry)
                    time.sleep(5)
            finally:
                claimed.unlink(missing_ok=True)
        time.sleep(1)


if __name__ == "__main__":
    main()
