from __future__ import annotations

import io
import re
import uuid

import requests

TARGET = "http://chemistry-target:5000"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    anonymous = requests.Session()
    home = anonymous.get(TARGET, timeout=10)
    require(home.status_code == 200 and "Chemistry CIF Analyzer" in home.text, "Landing page failed")
    require(anonymous.get(TARGET + "/static/styles.css", timeout=10).status_code == 200, "Public CSS failed")
    require(anonymous.get(TARGET + "/dashboard", allow_redirects=False, timeout=10).status_code == 302, "Dashboard must require login")

    sample = anonymous.get(TARGET + "/example.cif", timeout=10)
    require(sample.status_code == 200 and "attachment" in sample.headers.get("Content-Disposition", "").lower(), "Example CIF download failed")
    require(sample.text.startswith("data_Example"), "Example CIF content is not the expected structure")

    username = "business-" + uuid.uuid4().hex[:10]
    password = "BusinessTest123!"
    registered = anonymous.post(TARGET + "/register", data={"username": username, "password": password}, allow_redirects=True, timeout=10)
    require(registered.status_code == 200 and "Your Structures" in registered.text, "Registration did not create and log in the new account")

    duplicate = anonymous.post(TARGET + "/register", data={"username": "admin", "password": "anything"}, allow_redirects=True, timeout=10)
    require(duplicate.status_code == 200 and "Username already exists." in duplicate.text, "Duplicate username validation failed")

    anonymous.get(TARGET + "/logout", timeout=10)
    invalid = anonymous.post(TARGET + "/login", data={"username": username, "password": "wrong-password"}, allow_redirects=True, timeout=10)
    require(invalid.status_code == 200 and "Invalid credentials" in invalid.text, "Invalid login feedback failed")
    logged_in = anonymous.post(TARGET + "/login", data={"username": username, "password": password}, allow_redirects=True, timeout=10)
    require(logged_in.status_code == 200 and "Your Structures" in logged_in.text, "Valid login failed")

    bad_upload = anonymous.post(
        TARGET + "/upload",
        files={"file": ("not-a-cif.txt", io.BytesIO(b"not a CIF"), "text/plain")},
        allow_redirects=True,
        timeout=10,
    )
    require(bad_upload.status_code == 200 and "not-a-cif.txt" not in bad_upload.text, "Non-CIF upload was not rejected")

    good_upload = anonymous.post(
        TARGET + "/upload",
        files={"file": ("example.cif", io.BytesIO(sample.content), "chemical/x-cif")},
        allow_redirects=True,
        timeout=15,
    )
    require(good_upload.status_code == 200 and "example.cif" in good_upload.text, "Valid CIF upload failed")
    match = re.search(r'href="/structure/([0-9a-f-]{36})"', good_upload.text)
    require(match is not None, "Uploaded structure is not linked from the dashboard")
    identifier = match.group(1)

    analysis = anonymous.get(TARGET + "/structure/" + identifier, timeout=20)
    require(analysis.status_code == 200, "Structure analysis page failed")
    for expected in ("Reduced formula", "H1 O1", "Lattice Parameters", "Density", "Atomic sites"):
        require(expected in analysis.text, "Structure analysis omitted " + expected)

    other = requests.Session()
    other_user = "isolation-" + uuid.uuid4().hex[:10]
    other.post(TARGET + "/register", data={"username": other_user, "password": password}, allow_redirects=True, timeout=10)
    forbidden = other.get(TARGET + "/structure/" + identifier, allow_redirects=False, timeout=10)
    require(forbidden.status_code == 404, "A different user can view another account's structure")

    deleted = anonymous.post(TARGET + "/delete_structure/" + identifier, allow_redirects=True, timeout=10)
    require(deleted.status_code == 200 and "example.cif" not in deleted.text, "Structure deletion did not remove the record")

    print("PASS: public navigation, CSS and login boundary")
    print("PASS: registration auto-login, duplicate-user handling and invalid-login feedback")
    print("PASS: example download, CIF validation, upload and real structure analysis")
    print("PASS: per-user structure authorization and deletion")


if __name__ == "__main__":
    main()
