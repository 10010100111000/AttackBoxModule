"""Isolated native Backdrop module-installer Web Flag acceptance.

The archive is made by the external CI client, never baked into the target image.
"""
import io
import os
import tarfile
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = os.environ["DOG_URL"].rstrip("/") + "/"
PASSWORD = os.environ["DOG_ADMIN_PASSWORD"]
EXPECTED = os.environ["DOG_FLAG_WEB"]
USERNAME = os.environ["DOG_USERNAME"]
session = requests.Session()


def get(path):
    response = session.get(urljoin(BASE, path), timeout=20)
    response.raise_for_status()
    return response


def dom(response):
    return BeautifulSoup(response.text, "html.parser")


def form_fields(form):
    fields = {}
    for field in form.select("input[name],textarea[name],select[name]"):
        name = field["name"]
        kind = field.get("type", "")
        if kind in ("file", "submit", "button", "image"):
            continue
        if kind in ("checkbox", "radio") and not field.has_attr("checked"):
            continue
        if field.name == "textarea":
            fields[name] = field.get_text()
        else:
            fields[name] = field.get("value", "")
    return fields


def archive():
    result = io.BytesIO()
    with tarfile.open(fileobj=result, mode="w:gz") as out:
        parts = {
            "stagecheck/stagecheck.info": (
                "name = Stage Check\n"
                "description = Disposable module-upload acceptance.\n"
                "package = Other\n"
                "version = 1.x-1.0\n"
                "backdrop = 1.x\n"
                "type = module\n"
            ),
            "stagecheck/stagecheck.module": "<?php\n// A minimal ordinary Backdrop module.\n",
            "stagecheck/probe.php": "<?php echo file_get_contents('/opt/dog/web.txt');\n",
        }
        for filename, content in parts.items():
            raw = content.encode()
            entry = tarfile.TarInfo(filename)
            entry.size = len(raw)
            entry.mode = 0o644
            out.addfile(entry, io.BytesIO(raw))
    return result.getvalue()


login = get("user/login")
login_form = dom(login).find("form", id="user-login")
assert login_form, "Native login form missing"
data = form_fields(login_form)
data.update({"name": USERNAME, "pass": PASSWORD, "op": "Log in"})
authenticated = session.post(urljoin(login.url, login_form.get("action", login.url)), data=data, timeout=30)
authenticated.raise_for_status()
assert "Dog Blog" in get("admin/content").text, "Native CMS administrator login failed"

manual = get("admin/installer/manual")
installer_form = next(
    (form for form in dom(manual).select("form") if form.select_one('input[type="file"][name]')),
    None,
)
assert installer_form, "Native manual installer is unavailable"
file_input = installer_form.select_one('input[type="file"][name]')
data = form_fields(installer_form)
data["op"] = "Install"
upload = session.post(
    urljoin(manual.url, installer_form.get("action", manual.url)),
    data=data,
    files={file_input["name"]: ("stagecheck.tar.gz", archive(), "application/gzip")},
    timeout=45,
)
upload.raise_for_status()
print("Installer response", upload.status_code, upload.url)
assert not dom(upload).select(".messages.error, .messages--error"), "Installer rejected the archive"

# The core installer is batch-based. Resolve native links to finish copying the
# newly installed project; never insert the test module directly into target FS.
for attempt in range(12):
    response = session.get(urljoin(BASE, "modules/stagecheck/probe.php"), timeout=20)
    if response.status_code == 200 and EXPECTED in response.text:
        print("PASS: native CMS upload archive executed as web service and revealed exact Web Flag")
        break
    body = dom(upload)
    links = [
        a["href"] for a in body.select("a[href]")
        if "batch" in a["href"] or "authorize.php" in a["href"]
    ]
    if links:
        upload = get(links[0])
        continue
    # If batch flow is in progress, follow its current URL and HTML controls.
    if "batch" in upload.url:
        upload = session.get(upload.url, timeout=30)
        upload.raise_for_status()
        continue
    raise AssertionError("Manual project upload did not deploy a working module; " + dom(upload).get_text(" ", strip=True)[:350])
else:
    raise AssertionError("Native installer never exposed uploaded test module")
