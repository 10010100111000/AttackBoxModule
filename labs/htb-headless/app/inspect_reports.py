#!/usr/bin/env python3
"""Persistent Chromium reviewer with one browser profile and one CDP session."""
from pathlib import Path
import json
import subprocess
import time
import urllib.request
import websocket

REPORTS = Path("/home/dvir/app/hacking_reports")
BASE_URL = "http://127.0.0.1:5000"
PROFILE = "/tmp/headless-admin-chromium"
LAST_REVIEWED = Path("/tmp/headless-last-reviewed-report")
DEBUG_URL = "http://127.0.0.1:9222"


class Browser:
    def __init__(self):
        self.process = subprocess.Popen([
            "/usr/bin/chromium",
            "--headless=new",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-gpu",
            "--disable-crash-reporter",
            "--disable-breakpad",
            "--disable-extensions",
            "--disable-background-networking",
            "--no-first-run",
            "--no-default-browser-check",
            "--no-zygote",
            "--remote-debugging-address=127.0.0.1",
            "--remote-debugging-port=9222",
            "--remote-allow-origins=*",
            "--user-data-dir=" + PROFILE,
            "about:blank",
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.ws = None
        self.next_id = 0
        self._connect()

    def _connect(self):
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                raise RuntimeError("Chromium exited before its DevTools endpoint became ready")
            try:
                with urllib.request.urlopen(DEBUG_URL + "/json/list", timeout=2) as response:
                    targets = json.load(response)
                page = next(item for item in targets if item.get("type") == "page")
                self.ws = websocket.create_connection(
                    page["webSocketDebuggerUrl"], timeout=5, origin="http://localhost"
                )
                self.command("Page.enable")
                self.command("Runtime.enable")
                return
            except Exception:
                time.sleep(0.25)
        raise RuntimeError("Chromium DevTools endpoint did not become ready")

    def command(self, method, params=None, timeout=12):
        self.next_id += 1
        command_id = self.next_id
        self.ws.send(json.dumps({
            "id": command_id,
            "method": method,
            "params": params or {},
        }))
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            message = json.loads(self.ws.recv())
            if message.get("id") == command_id:
                if "error" in message:
                    raise RuntimeError(f"Chromium CDP {method}: {message['error']}")
                return message.get("result", {})
        raise TimeoutError(f"Chromium CDP command timed out: {method}")

    def visit(self, url):
        self.command("Page.navigate", {"url": url})
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            message = json.loads(self.ws.recv())
            if message.get("method") == "Page.loadEventFired":
                break
        else:
            raise TimeoutError("Chromium page load timed out: " + url)
        result = self.command("Runtime.evaluate", {
            "expression": "document.body ? document.body.innerText : ''",
            "returnByValue": True,
            "awaitPromise": True,
        })
        return result.get("result", {}).get("value", "")

    def close(self):
        if self.ws:
            self.ws.close()
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()


def main():
    REPORTS.mkdir(parents=True, exist_ok=True)
    browser = Browser()
    try:
        # One persistent browser context: loopback admin cookie survives navigation.
        browser.visit(BASE_URL + "/")
        dashboard = browser.visit(BASE_URL + "/dashboard")
        if "System Health Report" not in dashboard:
            raise RuntimeError("loopback browser session did not receive the admin dashboard")
        Path("/tmp/headless-admin-review.ready").write_text("ready\n", encoding="utf-8")
        seen = set()
        while True:
            for report in sorted(REPORTS.glob("*.html")):
                if report.name in seen:
                    continue
                try:
                    dom = browser.visit(BASE_URL + "/hacking_reports/" + report.stem)
                    if "Hacking Attempt Detected" not in dom:
                        raise RuntimeError("reviewed URL did not return the expected report page")
                    LAST_REVIEWED.write_text(report.name + "\n", encoding="utf-8")
                    print("Reviewed report:", report.name, flush=True)
                    seen.add(report.name)
                except Exception as error:
                    print("Report review failed:", report.name, repr(error), flush=True)
            time.sleep(0.5)
    finally:
        browser.close()


if __name__ == "__main__":
    main()
