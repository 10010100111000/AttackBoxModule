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
bad = submit(get("user/login"), "user-login", {"name": "editor", "pass": "invalid-test-password"})
assert soup(bad).select_one('input[name="pass"]'), "Unexpected successful login"
submit(get("user/login"), "user-login", {"name": "editor", "pass": PASSWORD})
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
logout = next((a for a in soup(get("/")).select("a[href]") if "logout" in a["href"]), None)
assert logout
result = get(logout["href"])
confirm = soup(result).select_one('form[id*="logout"]')
if confirm:
    submit(result, confirm["id"], {})
restricted = session.get(urljoin(BASE, "admin/content"), timeout=20)
assert restricted.status_code in (401, 403) or "user/login" in restricted.url or soup(restricted).select_one('input[name="pass"]')
print("Native navigation, content, password reset UI, login, persistent edit and logout: PASS")
