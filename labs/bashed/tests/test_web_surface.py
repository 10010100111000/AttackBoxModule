#!/usr/bin/env python3
"""Network-only checks for the reconstructed public Bashed website."""
from html.parser import HTMLParser
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit, urlencode
from urllib.request import Request, urlopen

BASE = os.environ.get("TARGET_URL", "http://bashed-target").rstrip("/") + "/"


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.images = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        if tag == "img" and attrs.get("src"):
            self.images.append(attrs["src"])


def request(path, data=None):
    url = urljoin(BASE, path.lstrip("/"))
    req = Request(url, data=data)
    try:
        with urlopen(req, timeout=10) as response:
            return response.status, response.read(), response.headers
    except HTTPError as error:
        return error.code, error.read(), error.headers


def get(path, marker=None):
    status, body, headers = request(path)
    assert status == 200, f"{path}: HTTP {status}"
    if marker:
        assert marker.encode() in body, f"{path}: missing marker {marker!r}"
    return body.decode("utf-8", errors="replace")


pages = {
    "/": "Arrexel's Development Site",
    "/index.html": "PHPBash",
    "/about.html": "About this development site",
    "/single.html": "PHPBash: a semi-interactive web shell",
    "/contact.html": "Get in touch",
}
parsed = {}
for path, marker in pages.items():
    parsed[path] = PageLinks()
    parsed[path].feed(get(path, marker))
    print(f"PASS: {path}", flush=True)

# Every local link and image shown by the public pages must resolve.
for source, page in parsed.items():
    for target in page.links + page.images:
        if target.startswith(("mailto:", "tel:", "javascript:", "#", "https://", "http://")):
            continue
        target_path = urlsplit(urljoin(BASE, target)).path or "/"
        status, _, _ = request(target_path)
        assert status == 200, f"{source} links to {target_path}, HTTP {status}"
print("PASS: all internal navigation links and image assets resolve", flush=True)

# Keep the source-backed project article, while preserving the original need
# to discover unlinked development resources independently.
home = get("/")
article = get("/single.html")
assert "/single.html" in home and "https://github.com/Arrexel/phpbash" in article
for path in pages:
    public = get(path)
    assert "/dev/" not in public, f"{path} discloses the hidden development directory"
    assert "/uploads/" not in public, f"{path} discloses the upload directory"
print("PASS: project context remains visible; public pages do not disclose hidden directories", flush=True)

# The original directory-discovery surfaces are real Apache directory indexes.
dev = get("/dev/", "phpbash.php")
assert "phpbash.min.php" in dev
php_dir = get("/php/", "sendMail.php")
get("/uploads/")
full_shell = get("/dev/phpbash.php", "sendCommand")
min_shell = get("/dev/phpbash.min.php", "sendCommand")
assert "sendCommand" in full_shell and "sendCommand" in min_shell
print("PASS: /dev, /php and /uploads directory surfaces; both pinned PHPBash copies", flush=True)

# Contact form is a real local workflow, with validation and persistent storage.
contact = get("/contact.html")
assert 'action="/php/sendMail.php"' in contact
bad_status, _, _ = request("/php/sendMail.php", urlencode({
    "name": "Example", "email": "not-an-email", "message": "short"
}).encode())
assert bad_status == 422, f"invalid contact data should return 422, got {bad_status}"
good_status, good_body, _ = request("/php/sendMail.php", urlencode({
    "name": "Bashed CI Visitor",
    "email": "visitor@example.test",
    "message": "Please contact me about the development site.",
}).encode())
assert good_status == 200 and b"Message received" in good_body
assert b"No external email has been sent" in good_body
print("PASS: contact form validates input and saves locally without claiming email delivery", flush=True)

# The contact handler must not be presented as a navigable GET page.
get_status, _, _ = request("/php/sendMail.php")
assert get_status == 405, f"contact handler GET should return 405, got {get_status}"
print("PASS: contact handler method boundary", flush=True)
