"""Native HTTP business acceptance; not a vulnerability/Flag E2E."""
import os
import re
import time
from urllib.parse import urljoin, urlsplit
import requests
from bs4 import BeautifulSoup

BASE = os.environ["DOG_URL"].rstrip("/") + "/"
PASSWORD = os.environ["DOG_ADMIN_PASSWORD"]
MAIL_BASE = os.environ["DOG_MAIL_URL"].rstrip("/") + "/"
session = requests.Session()

def get(path):
    response = session.get(urljoin(BASE, path), timeout=20)
    response.raise_for_status()
    return response

def soup(response):
    return BeautifulSoup(response.text, "html.parser")

def submit(response, form_id, changes, action=None, client=session):
    form = soup(response).find("form", id=form_id)
    assert form is not None, form_id
    data = {}
    for element in form.select("input[name], textarea[name], select[name]"):
        name = element["name"]
        kind = element.get("type", "")
        if kind in ("submit", "button", "file", "image"):
            continue
        if kind in ("checkbox", "radio") and not element.has_attr("checked"):
            continue
        if element.name == "textarea":
            data[name] = element.get_text()
        elif element.name == "select":
            option = element.find("option", selected=True) or element.find("option")
            if option:
                data[name] = option.get("value", option.get_text())
        else:
            data[name] = element.get("value", "")
    buttons = form.select('input[type="submit"][name], button[type="submit"][name]')
    button = next((b for b in buttons if b.get("value", b.get_text(strip=True)) == action), None) if action else next(iter(buttons), None)
    if action:
        assert button is not None, f"Missing expected {action} action"
    if button:
        data[button["name"]] = button.get("value", button.get_text(strip=True))
    data.update(changes)
    result = client.post(urljoin(response.url, form.get("action", response.url)), data=data, timeout=30)
    result.raise_for_status()
    return result

home = get("/")
assert "Dog Blog" in home.text
# Verify the upstream CSS/JS and visible site imagery are served, not 404 placeholders.
from urllib.parse import urlparse
base_host = urlparse(BASE).netloc
for page in (home, get("about"), get("user/login")):
    doc = soup(page)
    for tag, attribute in (("link[rel~='stylesheet'][href]", "href"), ("script[src]", "src"), ("img[src]", "src")):
        for resource in doc.select(tag):
            link = urljoin(page.url, resource.get(attribute, ""))
            parsed = urlparse(link)
            if parsed.scheme not in ("http", "https") or parsed.netloc != base_host:
                continue
            asset = session.get(link, timeout=20)
            assert asset.status_code == 200, f"Broken native asset: {link} => {asset.status_code}"

titles = [
    "A guide to daily dog walks",
    "Preparing a home for a rescue dog",
    "Simple enrichment for rainy afternoons",
    "Choosing a comfortable harness",
]
for title in titles:
    link = next((a for a in soup(home).select("a[href]") if a.get_text(strip=True) == title), None)
    assert link, title
    detail = get(link["href"])
    assert title in detail.text

# Real non-security editorial pages must be discoverable through native menus.
for label, expected in (
    ("FAQ", "Frequently Asked Questions"),
    ("Community", "Community Guidelines"),
):
    link = next((a for a in soup(home).select("a[href]") if a.get_text(strip=True) == label), None)
    assert link, f"Missing native main menu item: {label}"
    response = get(link["href"])
    assert expected in response.text, f"Native page does not load: {label}"
    if label == "FAQ":
        assert "password reset" in response.text.lower(), "FAQ does not describe the native password-reset workflow"
        assert 'href="/mail/"' not in response.text, "FAQ must not publish the private Mailpit inbox"

assert "small community" in get("about").text
# The CI Mailpit listener is not routed through the player-facing Apache site.
public_inbox = session.get(urljoin(BASE, "mail/"), timeout=20)
public_api = session.get(urljoin(BASE, "mail/api/v1/search"), timeout=20)
assert "Mailpit" not in public_inbox.text and "Mailpit" not in public_api.text, "Password-reset inbox is publicly exposed"
search_page = get("search")
search_form = next((f for f in soup(search_page).select("form[id]") if f.select_one('input[name="keys"]')), None)
assert search_form, "Missing native search form"
match = submit(search_page, search_form["id"], {"keys": "harness"})
assert titles[3] in match.text
search_page = get("search")
search_form = next((f for f in soup(search_page).select("form[id]") if f.select_one('input[name="keys"]')), None)
assert search_form
empty = submit(search_page, search_form["id"], {"keys": "nonexistentwordqzxk"})
assert "no results" in empty.text.lower() or "no search results" in empty.text.lower()
assert soup(get("user/password")).select_one('input[name="name"]')
bad = submit(get("user/login"), "user-login", {"name": "tiffany", "pass": "invalid-test-password"})
assert soup(bad).select_one('input[name="pass"]'), "Unexpected successful login"
submit(get("user/login"), "user-login", {"name": "tiffany", "pass": PASSWORD})
admin = get("admin/content")
assert "A guide to daily dog walks" in admin.text
edit = next((a for a in soup(admin).select("a[href]") if a.get_text(strip=True) == titles[0]), None)
assert edit
article = get(edit["href"])
edit_link = next((a for a in soup(article).select("a[href]") if a.get_text(strip=True) == "Edit"), None)
assert edit_link
editor = get(edit_link["href"])
form = soup(editor).select_one('form[id$="-node-form"]')
assert form
updated = titles[0] + " — revised"
saved = submit(editor, form["id"], {"title": updated}, action="Save")
errors = soup(saved).select(".messages.error, .messages--error, .form-item .error")
assert not errors, "Native save returned a validation error"
assert updated in get("admin/content").text, "Edit did not persist in content listing"
updated_link = next((a for a in soup(get("admin/content")).select("a[href]") if a.get_text(strip=True) == updated), None)
assert updated_link, "Updated article missing from CMS content listing"
assert updated in soup(get(updated_link["href"])).get_text(" ", strip=True), "Updated article not rendered"
# Exercise the native authoring workflow, not just the existing seeded rows.
new_post = get("node/add/post")
post_form = soup(new_post).select_one('form[id$="-node-form"]')
assert post_form is not None, "Native new-article form missing"
new_title = "Community walk announcement"
body_field = next((e.get("name") for e in post_form.select("textarea[name]") if "body" in e.get("name", "")), None)
new_values = {"title": new_title}
if body_field:
    new_values[body_field] = "Our local group meets every Saturday for short walks and pet care discussions."
created = submit(new_post, post_form["id"], new_values, action="Save")
create_errors = soup(created).select(".messages.error, .messages--error, .form-item .error")
assert not create_errors, "Native create form returned errors"
listing = get("admin/content")
assert new_title in listing.text, "New post did not persist in CMS"
new_link = next((a for a in soup(listing).select("a[href]") if a.get_text(strip=True) == new_title), None)
assert new_link, "New post route missing"
assert new_title in get(new_link["href"]).text
if os.environ.get("DOG_NEW_POST_URL_FILE"):
    with open(os.environ["DOG_NEW_POST_URL_FILE"], "w", encoding="utf-8") as handle:
        handle.write(urljoin(BASE, new_link["href"]))

# Check representative internal navigation rather than accepting dead placeholder links.
for destination in ("about", "search", "user/login", "user/password", new_link["href"]):
    target = get(destination)
    assert target.status_code == 200, f"Broken native route: {destination}"
logout = next((a for a in soup(get("/")).select("a[href]") if "logout" in a["href"]), None)
assert logout
result = get(logout["href"])
confirm = soup(result).select_one('form[id*="logout"]')
if confirm:
    submit(result, confirm["id"], {})
restricted = session.get(urljoin(BASE, "admin/content"), timeout=20)
assert restricted.status_code in (401, 403) or "user/login" in restricted.url or soup(restricted).select_one('input[name="pass"]')
print("Native navigation, search, authentication, create/edit persistence and logout: PASS")

# Exercise Backdrop's actual password-reset mail through PHP mail() -> Mailpit SMTP.
# The inbox is local to this isolated target; no external email is sent.
mail_client = requests.Session()
inbox = mail_client.get(MAIL_BASE, timeout=20)
inbox.raise_for_status()
assert "Mailpit" in inbox.text, "Local Mailpit inbox is not available"
reset_page = mail_client.get(urljoin(BASE, "user/password"), timeout=20)
reset_page.raise_for_status()
reset_form = soup(reset_page).find("form")
assert reset_form is not None and reset_form.select_one('input[name="name"]'), "Native password-reset request form missing"
reset_request = submit(reset_page, reset_form.get("id"), {"name": "tiffany"}, client=mail_client)
assert reset_request.status_code == 200, "Native password-reset request did not complete"

messages = []
for attempt in range(20):
    response = mail_client.get(
        urljoin(MAIL_BASE, "api/v1/search"),
        params={"query": "to:tiffany@dog.test"},
        timeout=20,
    )
    response.raise_for_status()
    messages = response.json().get("messages", [])
    if messages:
        break
    time.sleep(1)
assert messages, "Backdrop password-reset email was not captured by the real SMTP service"
message_id = messages[0]["ID"]
message_response = mail_client.get(urljoin(MAIL_BASE, f"api/v1/message/{message_id}"), timeout=20)
message_response.raise_for_status()
message = message_response.json()
reset_link = None
# Backdrop's plain-text mail can wrap a long one-time URL across lines.
# Reassemble the fixed-length URL-safe HMAC from the text body before using
# Mailpit's HTML preview, which may auto-link only the first wrapped line.
text_body = message.get("Text", "")
prefix = re.search(r"https?://[^/\s<>]+/user/reset/\d+/\d+/", text_body)
if prefix:
    tail = re.sub(r"\s+", "", text_body[prefix.end():])
    candidate = tail[:43]
    if re.fullmatch(r"[A-Za-z0-9_-]{43}", candidate):
        reset_link = prefix.group(0) + candidate
if not reset_link:
    for link in BeautifulSoup(message.get("HTML", ""), "html.parser").select("a[href]"):
        if "/user/reset/" in link.get("href", ""):
            reset_link = link["href"].rstrip(".,)")
            break
if not reset_link:
    match = re.search(r"""https?://[^\s<>"']+/user/reset/[^\s<>"']+""", text_body)
    if match:
        reset_link = match.group(0).rstrip(".,)")
assert reset_link, "Real password-reset email did not contain Backdrop's one-time reset link"
reset_link = reset_link.rstrip(".,)")
parts = urlsplit(reset_link)
reset_link = urljoin(BASE, parts.path + (("?" + parts.query) if parts.query else ""))
reset_parts = [part for part in parts.path.split("/") if part]
if len(reset_parts) >= 5:
    print("Reset link timestamp age: " + str(int(time.time()) - int(reset_parts[-2])))
    print("Reset link path segment lengths: " + repr([len(part) for part in reset_parts]))
    print("Reset link query and fragment lengths: " + repr((len(parts.query), len(parts.fragment))))
    print("Reset email text excerpt: " + re.sub(r"/user/reset/[^\s<>]+", "/user/reset/<redacted>", message.get("Text", ""))[:1200])
reset_form_page = mail_client.get(reset_link, timeout=20)
reset_form_page.raise_for_status()
all_forms = soup(reset_form_page).find_all("form")
password_form = next(
    (form for form in all_forms if len(form.select('input[type="password"][name^="pass"]')) >= 2),
    None,
)
assert password_form is not None, (
    "Native one-time password-reset form did not load with two password fields: "
    + reset_form_page.url + " | "
    + str([[(field.get("name"), field.get("type")) for field in form.select("input[name]")] for form in all_forms])
    + " | " + soup(reset_form_page).get_text(" ", strip=True)[:1200]
)
password_fields = [field.get("name") for field in password_form.select('input[type="password"][name^="pass"]')]
new_password = "DogMailReset-2026!Verified"
password_data = {name: new_password for name in password_fields}
password_saved = submit(reset_form_page, password_form.get("id"), password_data, action="Save password & log in", client=mail_client)
assert "Your account password has been updated" in password_saved.text, "Backdrop did not confirm password reset"

# Prove the new password works in a fresh anonymous login session.
mail_client.get(urljoin(BASE, "user/logout"), timeout=20)
login_page = mail_client.get(urljoin(BASE, "user/login"), timeout=20)
logged_in = submit(login_page, "user-login", {"name": "tiffany", "pass": new_password}, client=mail_client)
assert "tiffany" in logged_in.text.lower() or "log out" in logged_in.text.lower(), "New password did not authenticate"
assert "Community walk announcement" in mail_client.get(urljoin(BASE, "admin/content"), timeout=20).text
print("PASS: native Backdrop password-reset email captured by Mailpit, one-time link used, and new password authenticated")
