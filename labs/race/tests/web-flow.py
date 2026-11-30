#!/usr/bin/env python3
import http.cookiejar
import os
import re
import sys
import urllib.parse
import urllib.request
from html.parser import HTMLParser

BASE = os.environ.get("RACE_BASE_URL", "http://127.0.0.1:18080").rstrip("/")

class FormParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inputs = []
        self.forms = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "form":
            self.current = {"action": attrs.get("action", ""), "method": attrs.get("method", "get").lower(), "inputs": []}
            self.forms.append(self.current)
        elif tag == "input" and self.current is not None:
            self.current["inputs"].append(attrs)

    def handle_endtag(self, tag):
        if tag == "form":
            self.current = None

def request(opener, path, data=None):
    url = BASE + path
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data is not None else None)
    req.add_header("User-Agent", "TryToPwn-Race-E2E/1.0")
    return opener.open(req, timeout=15)

def extract_form(html, path, username=None, password=None, task=None):
    parser = FormParser()
    parser.feed(html)
    if not parser.forms:
        raise RuntimeError(f"No form found at {path}")
    form = parser.forms[0]
    fields = {}
    user_field = None
    pass_field = None
    for item in form["inputs"]:
        name = item.get("name")
        if not name:
            continue
        if item.get("type", "").lower() == "hidden":
            fields[name] = item.get("value", "")
        if name.endswith("[username]") or name == "username":
            user_field = name
        if name.endswith("[password]") or name == "password":
            pass_field = name
    if username is not None:
        if user_field is None:
            raise RuntimeError(f"Username field missing at {path}")
        fields[user_field] = username
    if password is not None:
        if pass_field is None:
            raise RuntimeError(f"Password field missing at {path}")
        fields[pass_field] = password
    if task:
        fields["task"] = task
    action = form["action"] or path
    if not action.startswith("/"):
        action = urllib.parse.urljoin(path.rstrip("/") + "/", action)
    return action, fields

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))

print("CHECK backup account login form")
login_path = "/racers/admin/login"
login_html = request(opener, login_path).read().decode("utf-8", "replace")
action, fields = extract_form(
    login_html, login_path,
    username="backup",
    password="Wedobackupswithsecur3password5.Noonecanhackus!",
    task="login",
)
request(opener, action, fields).read()
tools = request(opener, "/racers/admin/tools").read().decode("utf-8", "replace")
if "data-backup" not in tools and "Backup Now" not in tools:
    raise RuntimeError("backup user did not reach Grav Admin Tools backup UI")
print("PASS backup account authenticated and Tools backup UI is available")

print("CHECK Patrick password-reset request")
forgot_path = "/racers/admin/forgot"
forgot_html = request(opener, forgot_path).read().decode("utf-8", "replace")
action, fields = extract_form(forgot_html, forgot_path, username="patrick", task="forgot")
request(opener, action, fields).read()
print("PASS real Grav Forgot Password form submitted")
