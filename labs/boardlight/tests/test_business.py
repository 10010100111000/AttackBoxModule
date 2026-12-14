import os
from html.parser import HTMLParser
from http.cookiejar import CookieJar
from urllib.parse import urlencode, urljoin
from urllib.request import build_opener, HTTPCookieProcessor, Request

BASE = os.environ.get("BOARDLIGHT_BASE", "http://crm.boardlight.trytopwn.test/").rstrip("/") + "/"
PUBLIC_BASE = os.environ.get("BOARDLIGHT_BASE_PUBLIC", "http://boardlight.trytopwn.test/").rstrip("/") + "/"
IP_BASE = os.environ.get("BOARDLIGHT_IP_BASE", "http://127.0.0.1:18080/").rstrip("/") + "/"
CRM_HOST = "crm.boardlight.trytopwn.test"
PUBLIC_HOST = "boardlight.trytopwn.test"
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


def get_with_host(host, route="/"):
    request = Request(urljoin(PUBLIC_BASE, route), headers={"Host": host})
    with opener.open(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")


def get_ip_entry():
    request = Request(IP_BASE)
    with opener.open(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")


# The Web-only Challenge starts at the target IP:80. Apache's first/default
# virtual host must therefore serve the public site when the Host header is
# the target IP, before the learner discovers the company's base domain.
ip_entry_page = get_ip_entry()
assert "BoardLight" in ip_entry_page and 'id="login"' not in ip_entry_page, (
    "IP:80 initial entry did not serve the public/default company site"
)

# Reproduce the player's HTTP VHost discovery against one target IP.
# The public/default vhost is returned for an unknown Host; the CRM Host
# returns the native Dolibarr login form. This is not DNS-only discovery.
public_page = get_with_host(PUBLIC_HOST)
public_contact = get_with_host(PUBLIC_HOST, "/contact.php")
unknown_page = get_with_host("not-a-real-vhost.boardlight.trytopwn.test")
crm_page = get_with_host(CRM_HOST)
assert "BoardLight" in public_page, "Public/default virtual host did not serve the company site"
assert "info@boardlight.trytopwn.test" in public_contact, (
    "Public contact page no longer exposes the base domain used by the VHost discovery hint"
)
assert "BoardLight" in unknown_page and 'id="login"' not in unknown_page, (
    "Unknown Host did not fall back to the public/default virtual host"
)
assert 'id="login"' in crm_page and "17.0.0" in crm_page, (
    "The CRM virtual host did not expose the native Dolibarr 17.0.0 login page"
)
assert crm_page != unknown_page, "CRM VHost was not distinguishable from the default vhost"
print("PASS: IP:80 entry and HTTP Host comparison discover the hidden Dolibarr CRM virtual host")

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
