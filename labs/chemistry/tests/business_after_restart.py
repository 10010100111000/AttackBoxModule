from __future__ import annotations

import re

import requests

TARGET = "http://chemistry-target:5000"
USERNAME = "business-persistence"
PASSWORD = "BusinessTest123!"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    session = requests.Session()
    login = session.post(
        TARGET + "/login",
        data={"username": USERNAME, "password": PASSWORD},
        allow_redirects=True,
        timeout=10,
    )
    require(login.status_code == 200 and "Your Structures" in login.text, "Business account did not survive restart")

    dashboard = session.get(TARGET + "/dashboard", timeout=10)
    require("example.cif" in dashboard.text, "Uploaded CIF record did not survive restart")
    match = re.search(
        r'example\.cif.*?href="/structure/([0-9a-f-]{36})"',
        dashboard.text,
        re.S,
    )
    require(match is not None, "Persisted CIF record has no View link")

    structure_id = match.group(1)
    analysis = session.get(TARGET + "/structure/" + structure_id, timeout=20)
    require(analysis.status_code == 200, "Persisted CIF file could not be opened after restart")
    for expected in ("Reduced formula", "H1 O1", "Lattice Parameters", "Density", "Atomic sites"):
        require(expected in analysis.text, "Persisted structure view omitted " + expected)

    deleted = session.post(
        TARGET + "/delete_structure/" + structure_id,
        allow_redirects=True,
        timeout=10,
    )
    require(deleted.status_code == 200 and structure_id not in deleted.text, "Post-restart structure deletion failed")
    missing = session.get(
        TARGET + "/structure/" + structure_id,
        allow_redirects=False,
        timeout=10,
    )
    require(missing.status_code == 404, "Deleted post-restart structure remained accessible")

    session.get(TARGET + "/logout", timeout=10)
    protected = session.get(TARGET + "/dashboard", allow_redirects=False, timeout=10)
    require(protected.status_code == 302, "Post-restart logout did not invalidate the session")
    print("PASS: business login, persisted CIF record/file, structure analysis, deletion and logout after same-container restart")


if __name__ == "__main__":
    main()
