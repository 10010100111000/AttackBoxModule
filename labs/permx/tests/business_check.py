#!/usr/bin/env python3
"""External checks for the normal PermX website and Chamilo campus business flows."""
from __future__ import annotations

import os
import re
from urllib.parse import urlparse

import requests

HTTP_HOST = os.environ.get("PERMX_HTTP_HOST", "127.0.0.1")
HTTP_PORT = int(os.environ.get("PERMX_HTTP_PORT", "18080"))
BASE = f"http://{HTTP_HOST}:{HTTP_PORT}"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"[permx-business] {message}")


def make_session(host_header: str) -> requests.Session:
    session = requests.Session()
    session.trust_env = False
    session.headers.update({"Host": host_header})
    return session


default_session = requests.Session()
default_session.trust_env = False
r = default_session.get(BASE + "/", allow_redirects=False, timeout=20)
require(r.status_code == 302, f"default entry returned {r.status_code}")
location = r.headers.get("Location", "")
require(location == "http://permx.trytopwn.test/", f"unexpected default redirect: {location!r}")
domain = urlparse(location).hostname
assert domain
site_host = domain
www_host = f"www.{domain}"
lms_host = f"lms.{domain}"

site = make_session(site_host)
r = site.get(BASE + "/", timeout=20)
require(r.status_code == 200, f"static home returned {r.status_code}")
require("Practical skills for people who build, run and protect technology." in r.text, "static home content missing")
require("Davis Miller" in r.text and "admin@permx.trytopwn.test" in r.text, "static footer contact missing")

www = make_session(www_host)
r_www = www.get(BASE + "/", timeout=20)
require(r_www.status_code == 200 and r_www.text == r.text, "www vhost is not serving the same static homepage")

static_pages = {
    "/index.html": ["Practical skills for people who build, run and protect technology.", "PermX Training Ltd."],
    "/about.html": ["Training built around the work people actually do."],
    "/courses.html": ["Network Security Fundamentals", "Web Application Security", "Digital Learning Design", "Linux Operations Essentials"],
    "/team.html": ["Davis Miller", "Sarah Chen", "Marcus Owen"],
    "/testimonials.html": ["What learners and sponsors say.", "96%"],
    "/contact.html": ["Let's talk about your training needs.", "admin@permx.trytopwn.test", "PermX Online Campus"],
}
for path, markers in static_pages.items():
    response = site.get(BASE + path, timeout=20)
    require(response.status_code == 200, f"static route {path} returned {response.status_code}")
    for marker in markers:
        require(marker in response.text, f"{path} missing marker: {marker!r}")

for asset in (
    "/assets/css/style.css",
    "/assets/js/site.js",
    "/assets/img/logo.svg",
    "/assets/img/learning.svg",
):
    response = site.get(BASE + asset, timeout=20)
    require(response.status_code == 200 and len(response.content) > 100, f"static asset unavailable: {asset}")

missing = site.get(BASE + "/this-page-does-not-exist.html", timeout=20)
require(missing.status_code == 404, f"static 404 returned {missing.status_code}")
require("We couldn't find that page." in missing.text, "styled static 404 page missing")

lms = make_session(lms_host)
r = lms.get(BASE + "/", timeout=20)
require(r.status_code == 200, f"LMS home returned {r.status_code}")
for marker in ("PermX Online Campus", "Focused learning for modern technology teams.", 'action="/login.php"', "Network Security Fundamentals", "Web Application Security", "Digital Learning Design"):
    require(marker in r.text, f"LMS home missing marker: {marker!r}")

readme = lms.get(BASE + "/README.md", timeout=20)
require(readme.status_code == 200 and "# Chamilo 1.11.x" in readme.text, "Chamilo README.md not served normally")
changelog = lms.get(BASE + "/documentation/changelog.html", timeout=20)
require(changelog.status_code == 200 and "Chamilo 1.11.24" in changelog.text, "LMS changelog page unavailable")

courses = lms.get(BASE + "/courses.php", timeout=20)
require(courses.status_code == 200, f"LMS courses returned {courses.status_code}")
for marker in ("Network Security Fundamentals", "Web Application Security", "Digital Learning Design", "Sarah Chen", "NET101", "WEB202", "EDU110"):
    require(marker in courses.text, f"LMS courses missing marker: {marker!r}")
course_links = dict(re.findall(r'<h3><a href="/course\.php\?id=(\d+)">([^<]+)</a></h3>', courses.text))
by_title = {title: int(course_id) for course_id, title in course_links.items()}
require("Network Security Fundamentals" in by_title, "NET101 course link not found")
require("Digital Learning Design" in by_title, "EDU110 course link not found")

detail = lms.get(BASE + f"/course.php?id={by_title['Network Security Fundamentals']}", timeout=20)
require(detail.status_code == 200, f"course detail returned {detail.status_code}")
for marker in ("NET101", "Welcome to Network Security Fundamentals", "Packet capture workshop", "NET101 Syllabus", "Packet Analysis Worksheet"):
    require(marker in detail.text, f"course detail missing marker: {marker!r}")

search = lms.get(BASE + "/search.php", params={"q": "Network"}, timeout=20)
require(search.status_code == 200, f"search returned {search.status_code}")
for marker in ("Network Security Fundamentals", "Welcome to Network Security Fundamentals"):
    require(marker in search.text, f"search results missing marker: {marker!r}")
no_results = lms.get(BASE + "/search.php", params={"q": "zzzz-no-such-term-zzzz"}, timeout=20)
require(no_results.status_code == 200 and "No results were found" in no_results.text, "empty search state missing")

bad_login = lms.post(
    BASE + "/login.php",
    data={"username": "student", "password": "not-the-password"},
    allow_redirects=True,
    timeout=20,
)
require(bad_login.status_code == 200 and "Invalid username or password." in bad_login.text, "invalid login feedback missing")

login = lms.post(
    BASE + "/login.php",
    data={"username": "student", "password": "PermX_Student_2026!"},
    allow_redirects=True,
    timeout=20,
)
require(login.status_code == 200, f"valid login returned {login.status_code}")
for marker in ("Welcome back, Alex.", "Your learning", "Enrolled courses", "Network Security Fundamentals", "Web Application Security", "Sign out"):
    require(marker in login.text, f"authenticated LMS home missing marker: {marker!r}")

edu = lms.get(BASE + f"/course.php?id={by_title['Digital Learning Design']}", timeout=20)
require(edu.status_code == 200 and "Enrol in this course" in edu.text, "student enrolment action is missing for an unenrolled course")
require("Course design templates available" in edu.text, "EDU110 announcement missing")

logout = lms.get(BASE + "/logout.php", allow_redirects=True, timeout=20)
require(logout.status_code == 200 and "You have been signed out." in logout.text, "logout flow failed")
require("Sign in to Chamilo" in logout.text, "logout did not return to the public login view")

lms_missing = lms.get(BASE + "/missing-page-for-business-check", timeout=20)
require(lms_missing.status_code == 404 and "Page not found" in lms_missing.text, "LMS 404 page missing")
course_missing = lms.get(BASE + "/course.php?id=999999", timeout=20)
require(course_missing.status_code == 404 and "Course not found" in course_missing.text, "missing course handler failed")

print("PASS: PermX normal static website, LMS login/seed content, course detail, search, 404 and logout flows are functional.")
