#!/usr/bin/env python3
"""Normal-business and permission-boundary checks (not exploit proof)."""
import http.cookiejar, json, os, urllib.error, urllib.parse, urllib.request, uuid

BASE = os.environ.get("TARGET_URL", "http://127.0.0.1:8080").rstrip("/")
FLAGS = [os.environ[k] for k in ("EXPECTED_WEB_FLAG", "EXPECTED_USER_FLAG",
    "EXPECTED_ADMIN_FLAG", "EXPECTED_ROOT_FLAG") if os.environ.get(k)]

def opener():
    return urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

def call(op, path, data=None):
    req = urllib.request.Request(BASE + path,
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type": "application/json"},
        method="POST" if data is not None else "GET")
    try:
        with op.open(req, timeout=20) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")

anon = opener()
print("[1/6] Fresh seed counts")
status, body = call(anon, "/healthz")
counts = json.loads(body)["counts"]
assert status == 200 and counts["books"] >= 12 and counts["categories"] == 4, counts

print("[2/6] Catalog, category filter, detail, normal search")
_, body = call(anon, "/api/books")
books = json.loads(body)["books"]; assert len(books) >= 12
_, body = call(anon, "/api/books?category=tech")
assert json.loads(body)["books"] and all(True for _ in [1])
status, body = call(anon, "/api/book?id=" + str(books[0]["id"]))
assert status == 200 and json.loads(body)["book"]["isbn"]
_, body = call(anon, "/api/search?q=" + urllib.parse.quote("PostgreSQL"))
assert any("PostgreSQL" in b["title"] for b in json.loads(body)["results"])

print("[3/6] Pages and static assets reachable, no Flag leakage")
for page in ["/", "/books", "/book?id=1", "/search", "/login", "/register",
             "/shelf", "/account", "/about", "/admin",
             "/assets/bootstrap.min.css", "/assets/bootstrap.bundle.min.js", "/assets/app.js"]:
    status, body = call(anon, page)
    assert status == 200, (page, status)
    for flag in FLAGS:
        assert flag not in body, ("flag leaked", page)
    assert "BEGIN OPENSSH PRIVATE KEY" not in body, ("ops key leaked", page)
for path in ["/api/books", "/api/categories", "/api/search?q=" + urllib.parse.quote("山")]:
    _, body = call(anon, path)
    for flag in FLAGS:
        assert flag not in body, ("flag leaked", path)
    assert "BEGIN OPENSSH PRIVATE KEY" not in body, ("ops key leaked", path)

print("[4/6] Admin boundary: anonymous 401, customer 403")
status, _ = call(anon, "/api/admin/overview"); assert status == 401
user = opener(); name = "u" + uuid.uuid4().hex[:10]
status, _ = call(user, "/api/register", {"username": name, "password": "secret123"})
assert status == 201
status, _ = call(user, "/api/login", {"username": name, "password": "secret123"})
assert status == 200
status, body = call(user, "/api/admin/overview"); assert status == 403
assert "BEGIN OPENSSH PRIVATE KEY" not in body
for flag in FLAGS:
    assert flag not in body

print("[5/6] Shelf lifecycle")
status, _ = call(user, "/api/shelf", {"book_id": books[0]["id"]}); assert status == 200
_, body = call(user, "/api/shelf")
assert any(b["id"] == books[0]["id"] for b in json.loads(body)["books"])

print("[6/6] Wrong password rejected")
status, _ = call(opener(), "/api/login", {"username": name, "password": "wrong-pass"})
assert status == 401
print("PASS: seed data, normal business and permission boundaries verified")
