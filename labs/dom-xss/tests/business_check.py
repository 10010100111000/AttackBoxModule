#!/usr/bin/env python3
"""Engineering / normal-business checks (not player-side exploit proof).

Verifies fresh-seed business data and permission boundaries over HTTP:
seeded categories/articles are searchable, drafts and administrator data
are not reachable anonymously or as a customer, the Flag does not appear
in any public page or static asset, and a new customer sees only their
own tickets. Runs before browser_proof.py against the same fresh target.
"""
import http.cookiejar
import json
import os
import re
import urllib.error
import urllib.request
import uuid

BASE = os.environ.get("TARGET_URL", "http://dom-xss-target:8080").rstrip("/")
EXPECTED = os.environ["EXPECTED_FLAG"]


def opener():
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def call(op, path, data=None, csrf=None):
    headers = {"Content-Type": "application/json"}
    if csrf:
        headers["X-CSRF-Token"] = csrf
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(BASE + path, data=body, headers=headers,
                                 method="POST" if data is not None else "GET")
    try:
        with op.open(req, timeout=20) as res:
            return res.status, res.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode("utf-8", "replace")


anon = opener()
print("[1/6] Fresh seed counts")
status, body = call(anon, "/healthz")
counts = json.loads(body)["counts"]
assert status == 200 and counts["users"] >= 7 and counts["articles"] >= 13, counts
assert counts["tickets"] >= 6 and counts["internal_notes"] == 3, counts

print("[2/6] Seeded articles are listed, searchable and filterable")
_, body = call(anon, "/api/articles")
articles = json.loads(body)["articles"]
assert len(articles) >= 12, len(articles)
_, body = call(anon, "/api/articles?q=" + urllib.request.quote("发票"))
assert any(a["slug"] == "invoice-guide" for a in json.loads(body)["articles"])
_, body = call(anon, "/api/articles?category=billing")
assert json.loads(body)["articles"] and all(
    a["category_slug"] == "billing" for a in json.loads(body)["articles"])
status, body = call(anon, "/api/article?slug=invoice-guide")
assert status == 200 and "发票" in json.loads(body)["article"]["body"]

print("[3/6] Draft/internal content and admin data are not public")
status, _ = call(anon, "/api/article?slug=new-editor-preview")
assert status == 404, status
status, _ = call(anon, "/api/admin/internal-notes")
assert status == 401, status
status, _ = call(anon, "/api/tickets")
assert status == 401, status

print("[4/6] Flag absent from public pages and static assets")
for path in ("/", "/articles", "/search", "/share-card", "/embed/card.html",
             "/assets/app.js", "/assets/style.css", "/api/articles",
             "/api/categories"):
    status, body = call(anon, path)
    assert status == 200, (path, status)
    assert EXPECTED not in body, f"Flag leaked in public response {path}"
    assert not re.search(r"TTP\{[a-z2-7]{16}\}", body), f"Flag-shaped value in {path}"

print("[5/6] Customer boundary: own tickets only, no admin notes")
customer = opener()
username = "checker_" + uuid.uuid4().hex[:10]
status, body = call(customer, "/api/register", {
    "username": username, "display_name": "业务检查员",
    "password": "Checker-Pass-2026!"})
assert status == 200, body
csrf = json.loads(body)["csrf"]
status, body = call(customer, "/api/tickets")
assert status == 200 and json.loads(body)["tickets"] == [], body
status, _ = call(customer, "/api/admin/internal-notes")
assert status == 403, status
status, _ = call(customer, "/api/tickets/1")
assert status == 404, status  # seeded ticket of another customer

print("[6/6] Normal ticket lifecycle")
status, body = call(customer, "/api/tickets", {
    "subject": "业务检查工单", "category": "product", "priority": "low",
    "body": "验证工单创建与回复流程。"}, csrf=csrf)
assert status == 201, body
ticket_id = json.loads(body)["ticket_id"]
status, body = call(customer, f"/api/tickets/{ticket_id}/messages",
                    {"body": "补充说明：问题仍然存在。"}, csrf=csrf)
assert status == 200, body
status, body = call(customer, f"/api/tickets/{ticket_id}")
messages = json.loads(body)["messages"]
assert len(messages) == 2 and all(not m["internal_note"] for m in messages)
print("PASS: seed data, normal business and permission boundaries verified")
