"""HTTP business acceptance of the genuine Flask/SQLite editor (non-exploit tests)."""
import os
from urllib.parse import urljoin
import requests

BASE = os.environ.get("CODE_URL", "http://127.0.0.1:15000").rstrip("/") + "/"
session = requests.Session()

def page(path):
    res = session.get(urljoin(BASE, path), timeout=12)
    res.raise_for_status()
    return res

home = page("")
assert "Python Code Editor" in home.text
assert "main.py" in home.text
assert "Hello, world!" in home.text
assert "About Python Code Editor" in page("about").text
for asset in ("static/main.js", "static/style.css", "static/vendor/codemirror.js",
              "static/vendor/codemirror.css", "static/vendor/python.js"):
    data = page(asset)
    assert len(data.content) > 50, asset

r = session.post(urljoin(BASE, "run_code"), data={"code": "print(2+3)"}, timeout=12)
r.raise_for_status()
assert r.json()["output"].strip() == "5"
# The editor is actual Python execution in the Flask module's context,
# rather than a simulated interpreter or a fully isolated sandbox.
r = session.post(urljoin(BASE, "run_code"), data={"code": "print('db' in globals())"}, timeout=12)
r.raise_for_status()
assert r.json()["output"].strip() == "True", "editor did not expose its application runtime context"
r = session.post(urljoin(BASE, "run_code"), data={"code": "import os"}, timeout=12)
assert "restricted keywords" in r.json()["output"]
r = session.post(urljoin(BASE, "run_code"), data={"code": "print("}, timeout=12)
assert "SyntaxError" in r.json()["output"]
r = session.get(urljoin(BASE, "codes"), allow_redirects=False, timeout=12)
assert r.status_code == 302 and "/login" in r.headers["Location"]
r = session.post(urljoin(BASE, "save_code"), data={"name": "Private", "code": "print(8)"}, timeout=12)
assert r.status_code == 401

r = session.post(urljoin(BASE, "register"), data={"username": "acceptance_one", "password": "correct-horse-46"}, allow_redirects=True, timeout=12)
assert "Registration successful!" in r.text
r = session.post(urljoin(BASE, "login"), data={"username": "acceptance_one", "password": "incorrect"}, timeout=12)
assert "Invalid credentials" in r.text
r = session.post(urljoin(BASE, "login"), data={"username": "acceptance_one", "password": "correct-horse-46"}, timeout=12)
assert "My Codes" in r.text
r = session.post(urljoin(BASE, "save_code"), data={"name": "Weekday notes", "code": "print(11)"}, timeout=12)
r.raise_for_status()
code_id = r.json()["code_id"]
assert "Weekday notes" in page("codes").text
assert "print(11)" in page("?" + "code_id=" + str(code_id)).text

r = session.post(urljoin(BASE, "save_code"), data={"code_id": code_id, "name": "Updated notes", "code": "print(12)"}, timeout=12)
r.raise_for_status()
assert r.json()["code_id"] == code_id
assert "Updated notes" in page("codes").text
assert "print(12)" in page("?code_id=" + str(code_id)).text

other = requests.Session()
other.post(urljoin(BASE, "register"), data={"username": "acceptance_two", "password": "correct-horse-78"}, timeout=12)
other.post(urljoin(BASE, "login"), data={"username": "acceptance_two", "password": "correct-horse-78"}, timeout=12)
assert "Updated notes" not in other.get(urljoin(BASE, "codes"), timeout=12).text
assert "print(12)" not in other.get(urljoin(BASE, "?code_id=" + str(code_id)), timeout=12).text
res = other.post(urljoin(BASE, "delete_code/" + str(code_id)), timeout=12)
assert res.status_code == 404
res = session.post(urljoin(BASE, "delete_code/" + str(code_id)), timeout=12)
res.raise_for_status()
assert "No saved code yet" in page("codes").text
session.get(urljoin(BASE, "logout"), timeout=12)
assert "Login" in page("").text
print("PASS: native editor, execution, errors, static assets, registration, sessions, CRUD, ownership and logout")
