#!/usr/bin/env python3
"""Verify an authenticated WAV media upload through WordPress, not XXE.

The iXML external-entity callback is a separate, still-required release gate.
"""
import http.cookiejar
import os
import re
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

base = "http://%s:%s" % (os.getenv("METATWO_TEST_HOST", "127.0.0.1"), os.getenv("METATWO_HTTP_PORT", "18080"))
password = os.environ.get("METATWO_WP_MANAGER_PASSWORD") or Path("/tmp/metatwo-manager-password").read_text().strip()
cookies = http.cookiejar.CookieJar()
class LocalRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # WordPress may emit a canonical URL without the Docker host port.
        # Preserve the externally mapped origin while retaining the path.
        target = urllib.parse.urlsplit(newurl)
        origin = urllib.parse.urlsplit(base)
        if target.hostname in (origin.hostname, "127.0.0.1", "localhost"):
            newurl = base + urllib.parse.urlunsplit(("", "", target.path, target.query, target.fragment))
        return super().redirect_request(req, fp, code, msg, headers, newurl)

opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookies), LocalRedirect())
def fetch(path, data=None, headers=None):
    request = urllib.request.Request(base + path, data=data, headers=headers or {})
    with opener.open(request, timeout=30) as response:
        return response.read().decode("utf-8", "replace"), response.geturl()

form = urllib.parse.urlencode({
    "log": "manager", "pwd": password, "wp-submit": "Log In",
    "redirect_to": base + "/wp-admin/upload.php", "testcookie": "1",
}).encode()
fetch("/wp-login.php")
fetch("/wp-login.php", form)
page, url = fetch("/wp-admin/media-new.php")
if "wp-login.php" in url or "media-new.php" not in url:
    raise SystemExit("FAIL: manager cannot access media uploader: " + url)
# The classic uploader's _wpnonce is tied to media-form. Extract from its
# actual HTML rather than assuming a hard-coded value.
match = re.search(r"""name=["']_wpnonce["']\s+value=["']([^"']+)""", page)
if not match:
    match = re.search(r"""value=["']([^"']+)["']\s+name=["']_wpnonce["']""", page)
if not match:
    raise SystemExit("FAIL: media-new.php did not expose an upload nonce")
nonce = match.group(1)
# Minimal valid PCM RIFF/WAVE, with an ordinary iXML metadata chunk. This
# validates the upload route; it intentionally contains no external entity.
import struct
pcm = b"\x00\x00" * 800
fmt = struct.pack("<HHIIHH", 1, 1, 8000, 16000, 2, 16)
ixml = b"<BWFXML><PROJECT>MetaTwo upload smoke</PROJECT></BWFXML>"
def chunk(name, data):
    return name + struct.pack("<I", len(data)) + data + (b"\x00" if len(data) % 2 else b"")
body = b"WAVE" + chunk(b"fmt ", fmt) + chunk(b"iXML", ixml) + chunk(b"data", pcm)
wav = b"RIFF" + struct.pack("<I", len(body)) + body
boundary = "metatwo" + uuid.uuid4().hex
def part(name, value, filename=None, content_type=None):
    disposition = 'form-data; name="%s"' % name
    if filename:
        disposition += '; filename="%s"' % filename
    headers = ('--%s\r\nContent-Disposition: %s\r\n' % (boundary, disposition)).encode()
    if content_type:
        headers += ('Content-Type: %s\r\n' % content_type).encode()
    return headers + b"\r\n" + value + b"\r\n"
upload = (
    part("_wpnonce", nonce.encode()) +
    part("_wp_http_referer", b"/wp-admin/media-new.php") +
    part("html-upload", b"Upload") +
    part("async-upload", wav, "metatwo-smoke.wav", "audio/wav") +
    ("--%s--\r\n" % boundary).encode()
)
response, destination = fetch(
    "/wp-admin/media-new.php",
    upload,
    {"Content-Type": "multipart/form-data; boundary=" + boundary},
)
# WordPress's classic uploader redirects to upload.php on success; the
# destination is the Media Library, not an echo of the uploaded filename.
# Check the persisted attachment through the authenticated library instead.
library, library_url = fetch("/wp-admin/upload.php?mode=list&s=metatwo-smoke")
if "metatwo-smoke.wav" not in library:
    raise SystemExit(
        "FAIL: WAV attachment absent from authenticated Media Library "
        "(upload redirect %s; library %s; response %s)" %
        (destination, library_url, response[:180])
    )
print("PASS: manager authenticated and WAV attachment persisted in Media Library")
print("NOT VERIFIED: iXML external entity resolution and wp-config.php disclosure")
