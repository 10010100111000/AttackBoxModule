#!/usr/bin/env python3
"""Normal-business regression for lecturer course data isolation."""
import re
import tempfile
import time
from pathlib import Path

import requests
from openpyxl import Workbook

DOMAIN = "trytopwn.test"
PORTAL = "http://portal.guardian." + DOMAIN


def check(condition, label):
    if not condition:
        raise SystemExit("FAIL: " + label)
    print("PASS: " + label, flush=True)


def login(username, password, dashboard):
    session = requests.Session()
    response = session.post(
        PORTAL + "/login.php",
        data={"username": username, "password": password},
        allow_redirects=True,
        timeout=20,
    )
    page = session.get(PORTAL + dashboard, timeout=15)
    check(response.status_code == 200 and page.status_code == 200, username + " login")
    return session


def token(page):
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', page)
    if not match:
        raise RuntimeError("Upload CSRF token was not rendered")
    return match.group(1)


def main():
    student = login("GU0142023", "GU1234", "/student/home.php")
    filename = "lecturer-scope-" + str(time.time_ns()) + ".xlsx"
    with tempfile.TemporaryDirectory(prefix="guardian-scope-") as directory:
        workbook_path = Path(directory) / filename
        workbook = Workbook()
        workbook.active["A1"] = "Course ownership regression"
        workbook.save(workbook_path)

        page = student.get(PORTAL + "/student/submission.php", params={"id": "1"}, timeout=15)
        with workbook_path.open("rb") as source:
            uploaded = student.post(
                PORTAL + "/student/submission.php",
                params={"id": "1"},
                data={"csrf_token": token(page.text)},
                files={
                    "attachment": (
                        filename,
                        source,
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )
                },
                allow_redirects=True,
                timeout=25,
            )
        check(
            uploaded.status_code == 200 and "waiting for lecturer review" in uploaded.text,
            "student submits an assignment for the assigned lecturer",
        )

        sammy = login("sammy.treat", "SammyLecturer2026!", "/lecturer/index.php")
        sammy_queue = sammy.get(PORTAL + "/lecturer/submissions.php", timeout=15)
        check(filename in sammy_queue.text, "course lecturer sees the submission")
        position = sammy_queue.text.find(filename)
        match = re.search(r'data-submission-id="([0-9]+)"', sammy_queue.text[position:])
        check(match is not None, "course lecturer receives a valid preview link")
        submission_id = match.group(1)
        own_preview = sammy.get(
            PORTAL + "/lecturer/view-submission.php",
            params={"id": submission_id},
            timeout=20,
        )
        check(own_preview.status_code == 200, "course lecturer can preview the submission")

        crin = login("crin.hambidge", "CrinLecturer2026!", "/lecturer/index.php")
        crin_queue = crin.get(PORTAL + "/lecturer/submissions.php", timeout=15)
        check(filename not in crin_queue.text, "unrelated lecturer cannot list another course's submission")
        foreign_preview = crin.get(
            PORTAL + "/lecturer/view-submission.php",
            params={"id": submission_id},
            allow_redirects=False,
            timeout=15,
        )
        check(foreign_preview.status_code == 404, "unrelated lecturer cannot open another course's submission")

        admin = login("admin", "Admin2026!", "/admin/index.php")
        admin_queue = admin.get(PORTAL + "/lecturer/submissions.php", timeout=15)
        check(filename in admin_queue.text, "administrator retains cross-course review access")
        admin_preview = admin.get(
            PORTAL + "/lecturer/view-submission.php",
            params={"id": submission_id},
            timeout=20,
        )
        check(admin_preview.status_code == 200, "administrator can preview the submission")
        admin_lecturer_home = admin.get(
            PORTAL + "/lecturer/index.php",
            allow_redirects=False,
            timeout=15,
        )
        check(admin_lecturer_home.status_code == 403, "administrator does not enter the lecturer-only workspace")

    print("Guardian lecturer course-isolation smoke passed", flush=True)


if __name__ == "__main__":
    main()
