import threading
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

TARGET_URL = "http://saturn-target:1337"
ARTIFACTS = Path("/artifacts")
ARTIFACTS.mkdir(parents=True, exist_ok=True)
HITS = Counter()
USER_AGENTS = []

class NormalFixtureHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        HITS[self.path] += 1
        USER_AGENTS.append(self.headers.get("User-Agent", ""))
        if self.path != "/normal":
            self.send_error(404)
            return
        body = b"<!doctype html><html><body><main>SATURN_NORMAL_RESPONSE</main></body></html>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, _format, *_args):
        return

fixture = ThreadingHTTPServer(("0.0.0.0", 80), NormalFixtureHandler)
threading.Thread(target=fixture.serve_forever, daemon=True).start()
try:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page_errors = []
        page.on("pageerror", lambda error: page_errors.append(str(error)))
        response = page.goto(TARGET_URL + "/", wait_until="networkidle", timeout=30000)
        assert response is not None and response.status == 200
        assert page.title() == "Saturn Proxy"
        assert page.get_by_role("heading", name="Saturn Proxy").is_visible()
        page.wait_for_function("() => { const image = document.querySelector('img'); return image && image.complete && image.naturalWidth > 0; }")
        for asset in ("main.css","bootstrap.min.css","bootstrap.bundle.min.js","saturn.png"):
            assert page.request.get(TARGET_URL + "/static/" + asset).status == 200
        assert page.request.get(TARGET_URL + "/secret").status == 403
        page.screenshot(path=str(ARTIFACTS / "saturn-home.png"), full_page=True)

        page.locator("input[name='url']").fill("http://saturn-attacker/normal")
        with page.expect_navigation(wait_until="domcontentloaded"):
            page.get_by_role("button", name="Search").click()
        if page.locator("#result iframe").count() != 1:
            alert = page.locator(".alert").inner_text() if page.locator(".alert").count() else "(no alert rendered)"
            raise AssertionError(f"Normal proxy request was rejected: {alert}; fixture hits={dict(HITS)}; User-Agents={USER_AGENTS}")
        body = page.frame_locator("#result iframe").locator("body")
        body.wait_for()
        assert "SATURN_NORMAL_RESPONSE" in body.inner_text()
        assert HITS["/normal"] == 2, f"Expected two normal proxy requests, got {HITS['/normal']}"
        assert any("python-requests/" in agent.lower() for agent in USER_AGENTS)
        assert any("python-requests/" not in agent.lower() for agent in USER_AGENTS)
        page.screenshot(path=str(ARTIFACTS / "saturn-normal-proxy.png"), full_page=True)

        page.locator("input[name='url']").fill("http://127.0.0.1:1337/secret")
        with page.expect_navigation(wait_until="domcontentloaded"):
            page.get_by_role("button", name="Search").click()
        assert page.get_by_role("alert").inner_text().strip() == "Malicious input detected."
        page.screenshot(path=str(ARTIFACTS / "saturn-direct-loopback-blocked.png"), full_page=True)
        assert not page_errors, "Browser page errors: " + "; ".join(page_errors)
        browser.close()
    print("SATURN_G35_BROWSER=PASS")
finally:
    fixture.shutdown()
    fixture.server_close()
