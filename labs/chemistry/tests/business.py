from __future__ import annotations

import io
import re
import uuid

import requests

TARGET = "http://chemistry-target:5000"
PERSISTENT_USER = "business-persistence"
PERSISTENT_PASSWORD = "BusinessTest123!"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def upload(session, filename, content):
    return session.post(
        TARGET + "/upload",
        files={"file": (filename, io.BytesIO(content), "chemical/x-cif")},
        allow_redirects=True,
        timeout=15,
    )


def structure_id(page, filename):
    match = re.search(
        re.escape(filename) + r'.*?href="/structure/([0-9a-f-]{36})"',
        page,
        re.S,
    )
    require(match is not None, filename + " was not linked from the dashboard")
    return match.group(1)


def main():
    anonymous = requests.Session()
    home = anonymous.get(TARGET, timeout=10)
    require(home.status_code == 200 and "Chemistry CIF Analyzer" in home.text, "Landing page failed")
    for href in ('href="/login"', 'href="/register"'):
        require(href in home.text, "Landing page navigation is missing " + href)
    login_page = anonymous.get(TARGET + "/login", timeout=10)
    register_page = anonymous.get(TARGET + "/register", timeout=10)
    require(login_page.status_code == 200 and 'name="password"' in login_page.text, "Login page failed")
    require(register_page.status_code == 200 and "Create an account" in register_page.text, "Registration page failed")
    css = anonymous.get(TARGET + "/static/styles.css", timeout=10)
    require(css.status_code == 200 and "@media(max-width:600px)" in css.text, "Public responsive CSS failed")
    require(
        anonymous.get(TARGET + "/dashboard", allow_redirects=False, timeout=10).status_code == 302,
        "Dashboard must require login",
    )

    sample = anonymous.get(TARGET + "/example.cif", timeout=10)
    require(
        sample.status_code == 200
        and "attachment" in sample.headers.get("Content-Disposition", "").lower(),
        "Example CIF download failed",
    )
    require(sample.text.startswith("data_Example"), "Example CIF content is not the expected structure")
    static_sample = anonymous.get(TARGET + "/static/example.cif", timeout=10)
    require(
        static_sample.status_code == 200
        and static_sample.text.startswith("data_Example")
        and static_sample.content == sample.content,
        "The visible dashboard example.cif link does not return the same sample file",
    )

    registered = anonymous.post(
        TARGET + "/register",
        data={"username": PERSISTENT_USER, "password": PERSISTENT_PASSWORD},
        allow_redirects=True,
        timeout=10,
    )
    require(
        registered.status_code == 200 and "Your Structures" in registered.text,
        "Registration did not create and log in the new account",
    )
    for marker in ('href="/dashboard"', 'href="/logout"', 'href="/static/example.cif"', 'action="/upload"'):
        require(marker in registered.text, "Dashboard is missing visible control " + marker)

    duplicate = anonymous.post(
        TARGET + "/register",
        data={"username": PERSISTENT_USER, "password": PERSISTENT_PASSWORD},
        allow_redirects=True,
        timeout=10,
    )
    require(
        duplicate.status_code == 200 and "Username already exists." in duplicate.text,
        "Duplicate username validation failed",
    )

    anonymous.get(TARGET + "/logout", timeout=10)
    missing_password = anonymous.post(
        TARGET + "/login",
        data={"username": PERSISTENT_USER},
        allow_redirects=True,
        timeout=10,
    )
    require(
        missing_password.status_code == 200 and "Invalid credentials" in missing_password.text,
        "Missing-password login did not return normal validation feedback",
    )
    invalid = anonymous.post(
        TARGET + "/login",
        data={"username": PERSISTENT_USER, "password": "wrong-password"},
        allow_redirects=True,
        timeout=10,
    )
    require(invalid.status_code == 200 and "Invalid credentials" in invalid.text, "Invalid login feedback failed")
    logged_in = anonymous.post(
        TARGET + "/login",
        data={"username": PERSISTENT_USER, "password": PERSISTENT_PASSWORD},
        allow_redirects=True,
        timeout=10,
    )
    require(logged_in.status_code == 200 and "Your Structures" in logged_in.text, "Valid login failed")

    missing_upload = anonymous.post(TARGET + "/upload", allow_redirects=True, timeout=10)
    require(
        missing_upload.status_code == 200
        and "Please choose a CIF file." in missing_upload.text,
        "Missing-file upload did not return normal validation feedback",
    )
    bad_upload = upload(anonymous, "not-a-cif.txt", b"not a CIF")
    require(
        bad_upload.status_code == 200
        and "Only CIF files are accepted." in bad_upload.text
        and "not-a-cif.txt" not in bad_upload.text,
        "Non-CIF upload was not rejected",
    )

    malformed = upload(anonymous, "broken.cif", b"this is not a crystallographic information file")
    require(malformed.status_code == 200 and "broken.cif" in malformed.text, "CIF upload record was not created")
    malformed_id = structure_id(malformed.text, "broken.cif")
    malformed_view = anonymous.get(TARGET + "/structure/" + malformed_id, allow_redirects=True, timeout=15)
    require(
        malformed_view.status_code == 200
        and "Unable to parse this CIF file." in malformed_view.text,
        "Malformed CIF did not produce a useful application error",
    )
    anonymous.post(TARGET + "/delete_structure/" + malformed_id, allow_redirects=True, timeout=10)
    require(
        anonymous.get(TARGET + "/structure/" + malformed_id, allow_redirects=False, timeout=10).status_code == 404,
        "Deleted malformed structure remained accessible",
    )

    good_upload = upload(anonymous, "example.cif", sample.content)
    require(good_upload.status_code == 200 and "example.cif" in good_upload.text, "Valid CIF upload failed")
    persistent_id = structure_id(good_upload.text, "example.cif")
    analysis = anonymous.get(TARGET + "/structure/" + persistent_id, timeout=20)
    require(analysis.status_code == 200, "Structure analysis page failed")
    for expected in ("Reduced formula", "H1 O1", "Lattice Parameters", "Density", "Atomic sites"):
        require(expected in analysis.text, "Structure analysis omitted " + expected)
    require(
        'href="/dashboard"' in analysis.text and 'href="/logout"' in analysis.text
        and "Back to Dashboard" in analysis.text,
        "Structure view is missing its Dashboard/Logout navigation",
    )

    other = requests.Session()
    other_user = "isolation-" + uuid.uuid4().hex[:10]
    other.post(
        TARGET + "/register",
        data={"username": other_user, "password": PERSISTENT_PASSWORD},
        allow_redirects=True,
        timeout=10,
    )
    forbidden = other.get(TARGET + "/structure/" + persistent_id, allow_redirects=False, timeout=10)
    require(forbidden.status_code == 404, "A different user can view another account's structure")

    disposable = upload(anonymous, "delete-me.cif", sample.content)
    disposable_id = structure_id(disposable.text, "delete-me.cif")
    require(
        f'action="/delete_structure/{disposable_id}"' in disposable.text,
        "Dashboard is missing the visible Delete action for the uploaded structure",
    )
    deleted = anonymous.post(
        TARGET + "/delete_structure/" + disposable_id,
        allow_redirects=True,
        timeout=10,
    )
    require(deleted.status_code == 200 and disposable_id not in deleted.text, "Structure deletion did not remove the record")
    require(
        anonymous.get(TARGET + "/structure/" + disposable_id, allow_redirects=False, timeout=10).status_code == 404,
        "Deleted structure remained accessible",
    )

    anonymous.get(TARGET + "/logout", timeout=10)
    protected = anonymous.get(TARGET + "/dashboard", allow_redirects=False, timeout=10)
    require(protected.status_code == 302, "Logout did not invalidate the dashboard session")

    print("PASS: public landing, CSS and login boundary")
    print("PASS: registration, duplicate-user handling, invalid/valid login and logout")
    print("PASS: missing-file and unsupported-extension feedback")
    print("PASS: malformed CIF feedback and real CIF upload/structure analysis")
    print("PASS: per-user structure authorization and create/delete behavior")
    print("PASS: one valid user/structure pair retained for post-restart persistence acceptance")


if __name__ == "__main__":
    main()
