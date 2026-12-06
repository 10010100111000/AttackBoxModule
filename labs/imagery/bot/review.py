#!/usr/bin/env python3
"""Persistent Chromium reviewer for user-submitted bug reports."""
from __future__ import annotations

import asyncio
import json
import os
import time
from pathlib import Path

from pyppeteer import launch

BASE_URL = "http://127.0.0.1:8000"
PASSWORD_FILE = Path("/run/imagery/reviewer-password")
READY_FILE = Path("/run/imagery/bot.ready")
PROFILE = "/run/imagery/browser-profile"
EVIDENCE_DIR = Path("/run/imagery/evidence")


async def capture_admin_evidence(page) -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    # The seeded audit report contains the Web Flag. Mask report bodies in the
    # screenshot while retaining the real admin layout, counts and report titles.
    await page.addStyleTag({"content": "#bugReportsList .report-details { visibility: hidden !important; }"})
    await page.screenshot({"path": str(EVIDENCE_DIR / "admin-panel.png"), "fullPage": True})
    state = await page.evaluate("""() => ({
        memberCount: document.querySelector('#memberCount')?.textContent?.trim() || '',
        reportCount: document.querySelector('#reportCount')?.textContent?.trim() || '',
        reportTitles: Array.from(document.querySelectorAll('#bugReportsList .report-card h3'))
            .map(node => node.textContent.trim())
    })""")
    (EVIDENCE_DIR / "admin-panel.json").write_text(
        json.dumps(state, indent=2) + "\\n", encoding="utf-8"
    )


async def review_forever() -> None:
    password = PASSWORD_FILE.read_text(encoding="utf-8").strip()
    browser = await launch(
        executablePath="/usr/bin/chromium",
        headless=True,
        userDataDir=PROFILE,
        autoClose=False,
        args=[
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-gpu",
            "--disable-background-networking",
            "--disable-extensions",
            "--no-first-run",
        ],
        handleSIGINT=False,
        handleSIGTERM=False,
        handleSIGHUP=False,
    )
    page = await browser.newPage()
    page.setDefaultNavigationTimeout(15000)
    try:
        last_error = None
        for _ in range(60):
            try:
                await page.goto(BASE_URL, waitUntil="domcontentloaded")
                last_error = None
                break
            except Exception as error:
                last_error = error
                await asyncio.sleep(1)
        if last_error is not None:
            raise RuntimeError("Image Gallery did not become ready") from last_error
        result = await page.evaluate(
            """async (password) => {
                const response = await fetch('/login', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({username: 'admin@imagery.lab', password})
                });
                return {ok: response.ok, status: response.status};
            }""",
            password,
        )
        if not result or not result.get("ok"):
            raise RuntimeError("Administrator reviewer login failed")
        await page.reload(waitUntil="domcontentloaded")
        await page.evaluate("window.navigateTo('adminPanel')")
        await capture_admin_evidence(page)
        READY_FILE.touch()
        print("[imagery-reviewer] Chromium administrator session ready", flush=True)
        while True:
            try:
                await page.reload(waitUntil="domcontentloaded")
                await page.evaluate("window.navigateTo('adminPanel')")
                await capture_admin_evidence(page)
            except Exception as error:
                print("[imagery-reviewer] review refresh failed: " + type(error).__name__, flush=True)
            await asyncio.sleep(12)
    finally:
        await browser.close()


def main() -> None:
    READY_FILE.parent.mkdir(parents=True, exist_ok=True)
    while not PASSWORD_FILE.exists():
        time.sleep(0.5)
    asyncio.run(review_forever())


if __name__ == "__main__":
    main()
