import os
from html.parser import HTMLParser
from http.cookiejar import CookieJar
from urllib.parse import urlencode, urljoin
from urllib.request import build_opener, HTTPCookieProcessor, Request

BASE = os.environ.get("BOARDLIGHT_BASE", "http://crm.boardlight.trytopwn.test/").rstrip("/") + "/"
opener = build_opener(HTTPCookieProcessor(CookieJar()))

class LoginForm(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.action = None
        self.fields = {}
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "form" and attrs.get("id") == "login":
            self.active = True
            self.action = attrs.get("action", "")
        elif self.active and tag == "input" and attrs.get("name"):
            self.fields[attrs["name"]] = attrs.get("value", "")
    def handle_endtag(self, tag):
        if tag == "form":
            self.active = False

def get(path):
    with opener.open(urljoin(BASE, path), timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")

login = LoginForm()
login.feed(get(""))
assert login.action is not None and login.fields.get("token"), "Missing login form or token"
login.fields.update(username="admin", password=os.environ["ADMIN_PASSWORD"])
target = urljoin(BASE, login.action)
assert target.startswith(BASE), "Unexpected login target"
with opener.open(Request(target, data=urlencode(login.fields).encode()), timeout=30) as response:
    response.read()
for path, expected in [
    ("societe/list.php", "Northwind Fabrication"),
    ("product/list.php", "BL-100"),
    ("commande/list.php", "Northwind Fabrication"),
    ("compta/facture/list.php", "Northwind Fabrication"),
]:
    body = get(path)
    assert 'id="login"' not in body, f"Not authenticated: {path}"
    assert expected in body, f"Fixture not visible: {path}"
    print(f"OK {path}")
