"""Native HTTP business acceptance; not a vulnerability/Flag E2E."""
import os
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE = os.environ["DOG_URL"].rstrip("/") + "/"
PASSWORD = os.environ["DOG_ADMIN_PASSWORD"]
session = requests.Session()

def get(path):
    response = session.get(urljoin(BASE, path), timeout=20)
    response.raise_for_status()
    return response

def soup(response):
    return BeautifulSoup(response.text, "html.parser")

def submit(response, form_id, changes, action=None):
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
    result = session.post(urljoin(response.url, form.get("action", response.url)), data=data, timeout=30)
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

assert "small community" in get("about").text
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
