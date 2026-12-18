#!/usr/bin/env python3
from __future__ import annotations

import ipaddress
import os
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

BASE = os.environ.get("TARGET_URL", "http://127.0.0.1").rstrip("/")
ipaddress.ip_address(urlsplit(BASE).hostname or "")
checks = 0

def ok(condition: bool, label: str) -> None:
    global checks
    if not condition:
        raise AssertionError(label)
    checks += 1
    print(f"PASS: {label}", flush=True)

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))

    response = page.goto(BASE + "/", wait_until="domcontentloaded", timeout=30000)
    ok(response is not None and response.status == 200, "public development site returns HTTP 200")
    ok("Arrexel's Development Site" in page.title(), "homepage title identifies the development site")

    for path, title in [
        ("/about.html", "About"),
        ("/single.html", "PHPBash"),
        ("/contact.html", "Contact"),
    ]:
        response = page.goto(BASE + path, wait_until="domcontentloaded")
        ok(response is not None and response.status == 200, f"{path} is a reachable public page")
        ok(title.lower() in page.title().lower() or title.lower() in page.locator("body").inner_text().lower(),
           f"{path} has the expected page content")

    page.goto(BASE + "/contact.html", wait_until="domcontentloaded")
    page.locator('input[name="name"]').fill("Browser Visitor")
    page.locator('input[name="email"]').fill("visitor@example.test")
    page.locator('textarea[name="message"]').fill("Please send information about the development site.")
    page.get_by_role("button", name="Send Message").click()
    page.get_by_text("Message received", exact=False).wait_for(state="visible", timeout=10000)
    ok("No external email has been sent" in page.locator("body").inner_text(),
       "contact form clearly confirms local storage rather than pretending to send email")

    invalid = page.request.post(
        BASE + "/php/sendMail.php",
        form={"name": "Browser Visitor", "email": "invalid", "message": "Invalid contact data"},
    )
    ok(invalid.status == 422, "contact endpoint rejects an invalid email address")

    # The public article does not directly link the development shell.
    page.goto(BASE + "/", wait_until="domcontentloaded")
    ok(page.locator('a[href="/single.html"]').count() >= 1, "homepage links to the PHPBash project article")
    ok(page.locator('a[href="/dev/phpbash.php"]').count() == 0,
       "the development shell is not disclosed as a homepage navigation link")

    page.goto(BASE + "/dev/phpbash.php", wait_until="domcontentloaded")
    ok(page.locator("#inputtext").is_visible(), "original PHPBash command input is visible")
    page.wait_for_function("() => document.getElementById('username').innerText.includes('www-data@')", timeout=10000)
    prompt = page.locator("#username").inner_text()
    ok("www-data@" in prompt, "PHPBash initializes its browser prompt with the real www-data identity")

    command = page.locator("#inputtext")
    command.fill("whoami")
    command.press("Enter")
    page.wait_for_function(
        "() => document.querySelector('#output').innerText.includes('www-data')",
        timeout=10000,
    )
    ok("whoami" in page.locator("#output").inner_text() and "www-data" in page.locator("#output").inner_text(),
       "typing a command in the browser executes it and renders the real output")

    command.fill("cd /tmp")
    command.press("Enter")
    page.wait_for_function("() => document.querySelector('#username').innerText.includes('/tmp')", timeout=10000)
    ok("/tmp" in page.locator("#username").inner_text(), "cd updates the shell prompt's current directory")

    command.fill("upload")
    command.press("Enter")
    page.locator("#filebrowser").set_input_files({
        "name": "bashed-browser-upload.txt",
        "mimeType": "text/plain",
        "buffer": b"Bashed browser upload acceptance",
    })
    page.wait_for_function(
        "() => document.querySelector('#output').innerText.includes('bashed-browser-upload.txt successfully uploaded')",
        timeout=10000,
    )
    ok("bashed-browser-upload.txt successfully uploaded" in page.locator("#output").inner_text(),
       "the original PHPBash upload command opens the file picker and uploads to the current directory")

    command.fill("test -f /tmp/bashed-browser-upload.txt && echo UPLOAD_OK")
    command.press("Enter")
    page.wait_for_function("() => document.querySelector('#output').innerText.includes('UPLOAD_OK')", timeout=10000)
    ok("UPLOAD_OK" in page.locator("#output").inner_text(),
       "the uploaded file is present at the selected server-side path")

    command.fill("rm -f /tmp/bashed-browser-upload.txt")
    command.press("Enter")
    command.fill("clear")
    command.press("Enter")
    ok(page.locator("#output").inner_text().strip() == "", "PHPBash clear command resets the terminal output")

    ok(not errors, "no uncaught JavaScript errors in the public pages or PHPBash interface")
    print(f"BASHED DESKTOP CHROMIUM REVIEW PASS {checks} checks", flush=True)
    browser.close()
