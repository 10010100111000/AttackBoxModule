import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import requests

TARGET_URL = os.environ.get("TARGET_URL", "http://saturn-target:1337").rstrip("/")
EXPECTED_FLAG = os.environ["EXPECTED_FLAG"]
REQUESTS_UA = "python-requests/"

class DifferentialRedirectHandler(BaseHTTPRequestHandler):
    seen_user_agents = []

    def do_GET(self):
        user_agent = self.headers.get("User-Agent", "")
        self.seen_user_agents.append(user_agent)
        if REQUESTS_UA in user_agent.lower():
            self.send_response(302)
            self.send_header("Location", "http://127.0.0.1:1337/secret")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        body = b"SATURN_SAFEURL_VALIDATION_RESPONSE"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, _format, *_args):
        return

fixture = ThreadingHTTPServer(("0.0.0.0", 8080), DifferentialRedirectHandler)
threading.Thread(target=fixture.serve_forever, daemon=True).start()
try:
    session = requests.Session()
    home = session.get(TARGET_URL + "/", timeout=10)
    assert home.status_code == 200 and "Saturn Proxy" in home.text
    assert session.get(TARGET_URL + "/secret", timeout=10).status_code == 403
    direct = session.post(TARGET_URL + "/", data={"url":"http://127.0.0.1:1337/secret"}, timeout=15)
    assert "Malicious input detected." in direct.text
    result = session.post(TARGET_URL + "/", data={"url":"http://saturn-attacker:8080/"}, timeout=20)
    assert result.status_code == 200 and EXPECTED_FLAG in result.text
    agents = DifferentialRedirectHandler.seen_user_agents
    assert len(agents) == 2, f"Expected two requests, got {len(agents)}"
    assert any(REQUESTS_UA in agent.lower() for agent in agents)
    assert any(REQUESTS_UA not in agent.lower() for agent in agents)
    print("SATURN_E2E=PASS")
finally:
    fixture.shutdown()
    fixture.server_close()
