#!/usr/bin/env python3
"""Independent desktop Chromium review for Caption's portal and GitBucket UIs."""
import os
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

BASE = os.environ.get("CAPTION_BASE_URL", "http://caption.ttp").rstrip("/")
GITBUCKET = os.environ.get("CAPTION_GITBUCKET_URL", "http://caption.ttp:8080").rstrip("/")
MARGO_PASSWORD = os.environ.get("CAPTION_MARGO_PASSWORD", "vFr&cS2#0!")
ADMIN_PASSWORD = os.environ["CAPTION_ADMIN_PASSWORD"]
OUT = Path("artifacts")
OUT.mkdir(exist_ok=True)
CHECKS = []
ERRORS = []


def ok(value, label):
    assert value, label
    CHECKS.append(label)
    print("PASS:", label, flush=True)


def go(page, url, label):
    response = page.goto(url, wait_until="domcontentloaded", timeout=30000)
    ok(response is not None and response.status == 200, label + " returns HTTP 200")
    return response


def shot(page, name):
    page.screenshot(path=str(OUT / name), full_page=True)


def layout(page, label):
    metrics = page.evaluate("() => ({viewport: document.documentElement.clientWidth, document: document.documentElement.scrollWidth, body: document.body.scrollWidth})")
    ok(metrics["document"] <= metrics["viewport"] + 4 and metrics["body"] <= metrics["viewport"] + 4,
       label + " fits 1440px desktop viewport")


def assets(page, label):
    links = page.locator('link[rel~="stylesheet"][href]').evaluate_all("(nodes) => nodes.map(node => node.href)")
    local = [href for href in links if urlparse(href).netloc == urlparse(page.url).netloc]
    ok(len(local) >= 2, label + " references local stylesheets")
    for href in local:
        response = page.request.get(href, timeout=20000)
        ok(response.status == 200, label + " stylesheet loads")


def no_placeholders(page, label):
    count = page.locator('a[href="#"],a[href="javascript:void(0)"]').count()
    ok(count == 0, label + " has no placeholder links")


def portal_login(page, username, password, label):
    login = page.locator('form[action="/login"]')
    ok(login.count() == 1, label + " login form is present")
    login.locator('input[name="username"]').fill(username)
    login.locator('input[name="password"]').fill(password)
    login.locator('button[type="submit"]').click()
    page.wait_for_url("**/home", timeout=15000)
    ok(urlparse(page.url).path == "/home", label + " opens the portal dashboard")


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
    page = context.new_page()
    page.on("pageerror", lambda error: ERRORS.append(str(error)))

    print("[1/5] Public portal sign-in and operator dashboard", flush=True)
    go(page, BASE + "/login", "Caption portal sign-in")
    ok("Caption Networks" in page.title(), "Portal document title is correct")
    ok(page.get_by_role("heading", name="Welcome back.", exact=True).is_visible(), "Portal sign-in heading is visible")
    ok(page.locator('input[name="username"]').is_visible(), "Portal username field is visible")
    ok(page.locator('input[name="password"]').is_visible(), "Portal password field is visible")
    assets(page, "Portal sign-in")
    layout(page, "Portal sign-in")
    shot(page, "caption-login-desktop.png")

    page.locator('input[name="username"]').fill("margo")
    page.locator('input[name="password"]').fill("incorrect-password")
    page.locator('button[type="submit"]').click()
    page.wait_for_load_state("domcontentloaded")
    ok("The username or password was not accepted." in page.locator(".alert").inner_text(),
       "Invalid portal login displays clear feedback")
    shot(page, "caption-login-error-desktop.png")

    portal_login(page, "margo", MARGO_PASSWORD, "Margo operator")
    ok(page.get_by_role("heading", name="Good to see you, Margo Silva.", exact=True).is_visible(),
       "Operator dashboard greets the signed-in user")
    ok(page.locator("#sidenavAccordion .nav-link").filter(has_text="Firewalls").is_visible(), "Operator navigation exposes Firewalls")
    ok(page.locator("#sidenavAccordion .nav-link").filter(has_text="Routers").is_visible(), "Operator navigation exposes Routers")
    ok(page.locator("#sidenavAccordion .nav-link").filter(has_text="Support desk").is_visible(), "Operator navigation exposes Support desk")
    ok(page.locator("#sidenavAccordion .nav-link").filter(has_text="Audit trail").count() == 0, "Operator navigation hides supervisor audit")
    ok(page.locator("#sidenavAccordion .nav-link").filter(has_text="Log archive").count() == 0, "Operator navigation hides log archive")
    assets(page, "Operator dashboard")
    layout(page, "Operator dashboard")
    no_placeholders(page, "Operator dashboard")
    shot(page, "caption-dashboard-operator-desktop.png")

    print("[2/5] Firewall and router inventory workflows", flush=True)
    page.locator("#sidenavAccordion .nav-link").filter(has_text="Firewalls").click()
    page.wait_for_url("**/firewalls")
    ok(page.get_by_role("heading", name="Firewall inventory", exact=True).is_visible(),
       "Firewall inventory page opens")
    ok("fw-sao-01" in page.locator("table").inner_text(), "Firewall inventory lists seeded devices")
    page.locator('select[name="site"]').select_option(label="London")
    page.get_by_role("button", name="Apply filter", exact=True).click()
    page.wait_for_url("**/firewalls?site=London")
    firewall_text = page.locator("table").inner_text()
    ok("fw-lon-01" in firewall_text, "Firewall site filter returns the London device")
    ok("fw-sao-01" not in firewall_text, "Firewall site filter excludes other sites")
    assets(page, "Firewall inventory")
    layout(page, "Filtered firewall inventory")
    no_placeholders(page, "Firewall inventory")
    shot(page, "caption-firewalls-desktop.png")

    page.locator("#sidenavAccordion .nav-link").filter(has_text="Routers").click()
    page.wait_for_url("**/routers")
    ok(page.get_by_role("heading", name="Router inventory", exact=True).is_visible(),
       "Router inventory page opens")
    search = page.locator('input[name="q"]')
    search.fill("core")
    page.get_by_role("button", name="Search inventory", exact=True).click()
    page.wait_for_url("**/routers?q=core")
    router_text = page.locator("table").inner_text()
    ok("rtr-sao-core-01" in router_text, "Router search returns matching core devices")
    ok("rtr-lon-edge-01" not in router_text, "Router search excludes non-matching edge devices")
    layout(page, "Filtered router inventory")
    shot(page, "caption-routers-desktop.png")

    print("[3/5] Support ticket creation, persistence and role boundaries", flush=True)
    page.locator("#sidenavAccordion .nav-link").filter(has_text="Support desk").click()
    page.wait_for_url("**/support")
    ok(page.get_by_role("heading", name="Support desk", exact=True).is_visible(), "Support desk page opens")
    ok(page.locator('form input[name="subject"]').is_visible(), "Support subject field is visible")
    ok(page.locator('form textarea[name="message"]').is_visible(), "Support description field is visible")
    page.locator('input[name="subject"]').fill("Desktop browser review ticket")
    page.locator('textarea[name="message"]').fill("Synthetic acceptance request. No real customer data.")
    cookies_before = page.context.cookies(BASE)
    session_before = any(cookie["name"] == "session" and cookie["value"] for cookie in cookies_before)
    print("SUPPORT_SESSION_BEFORE", [cookie["name"] for cookie in cookies_before], flush=True)
    ok(session_before, "Margo browser session cookie exists before support submission")
    with page.expect_response(lambda response: response.url.endswith("/support") and response.request.method == "POST", timeout=15000) as ticket_response, page.expect_response(
        lambda response: response.request.method == "GET"
        and urlparse(response.url).path.startswith("/support/tickets/"),
        timeout=15000,
    ) as ticket_detail_response:
        page.get_by_role("button", name="Create support ticket", exact=True).click()
    ticket_post = ticket_response.value
    ticket_location = ticket_post.headers.get("location", "")
    print("SUPPORT_TICKET_POST", ticket_post.status, repr(ticket_location), flush=True)
    ok(ticket_post.status == 302
       and urlparse(ticket_location).path.startswith("/support/tickets/"),
       "Support ticket POST redirects to its detail page")
    detail_response = ticket_detail_response.value
    page.wait_for_url(
        lambda url: urlparse(url).path.startswith("/support/tickets/")
        or urlparse(url).path == "/login",
        timeout=15000,
    )
    ticket_path = urlparse(page.url).path
    ticket_heading = page.locator("main h1").inner_text().strip()
    print("SUPPORT_TICKET_DETAIL", detail_response.status,
          repr(detail_response.headers.get("location", "")),
          repr(page.url), repr(ticket_heading),
          "cookies", [cookie["name"] for cookie in page.context.cookies(BASE)], flush=True)
    ok(detail_response.status == 200,
       "Support ticket detail GET returns HTTP 200")
    session_after = any(cookie["name"] == "session" and cookie["value"]
                        for cookie in page.context.cookies(BASE))
    ok(session_after, "JWT login cookie survives the support confirmation flash")
    ok(ticket_path.startswith("/support/tickets/"),
       "New support ticket remains authenticated on its detail page")
    ok(ticket_heading == "Desktop browser review ticket",
       "New support ticket opens its detail page")
    ok("Synthetic acceptance request. No real customer data." in page.locator("main").inner_text(),
       "Support ticket detail displays the submitted message")
    ok("Your support request has been recorded." in page.locator("main").inner_text(),
       "Support ticket displays the saved confirmation")
    layout(page, "Support ticket detail")
    shot(page, "caption-support-ticket-desktop.png")
    page.get_by_role("link", name="← Back to support desk", exact=True).click()
    page.wait_for_url("**/support")
    ok("Desktop browser review ticket" in page.locator("table").inner_text(),
       "Support ticket persists in the operator's request list")
    layout(page, "Support desk with saved ticket")
    shot(page, "caption-support-desk-desktop.png")

    page.goto(BASE + "/admin/audit", wait_until="domcontentloaded")
    page.wait_for_url("**/home?err=role_error", timeout=15000)
    ok("Supervisor role required" in page.locator("main").inner_text(),
       "Operator is redirected from supervisor audit with a clear warning")
    log_denied = page.goto(BASE + "/logs", wait_until="domcontentloaded")
    ok(log_denied is not None and log_denied.status == 403,
       "Front proxy denies direct log archive access to an operator")
    page.goto(BASE + "/home", wait_until="domcontentloaded")
    page.get_by_role("link", name="Sign out", exact=True).click()
    page.wait_for_url("**/login")
    page.goto(BASE + "/home", wait_until="domcontentloaded")
    ok(urlparse(page.url).path == "/login", "Unauthenticated dashboard access returns to sign-in")

    print("[4/5] Supervisor dashboard, audit navigation and log archive", flush=True)
    admin_context = browser.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
    admin = admin_context.new_page()
    admin.on("pageerror", lambda error: ERRORS.append(str(error)))
    go(admin, BASE + "/login", "Supervisor sign-in")
    portal_login(admin, "admin", ADMIN_PASSWORD, "Supervisor")
    ok(admin.locator("#sidenavAccordion .nav-link").filter(has_text="Audit trail").is_visible(),
       "Supervisor navigation exposes audit trail")
    ok(admin.locator("#sidenavAccordion .nav-link").filter(has_text="Log archive").is_visible(),
       "Supervisor navigation exposes log archive")
    assets(admin, "Supervisor dashboard")
    layout(admin, "Supervisor dashboard")
    shot(admin, "caption-dashboard-supervisor-desktop.png")

    admin.locator("#sidenavAccordion .nav-link").filter(has_text="Audit trail").click()
    admin.wait_for_url("**/admin/audit")
    ok(admin.get_by_role("heading", name="Administrative audit trail", exact=True).is_visible(),
       "Supervisor audit trail page opens")
    # The audit details contain the Web checkpoint Flag; inspect only row presence,
    # never read, print, or screenshot its content.
    ok(admin.locator("table tbody tr").count() >= 3, "Supervisor audit table contains seeded events")
    layout(admin, "Supervisor audit trail")

    log_link = admin.locator("#sidenavAccordion .nav-link").filter(has_text="Log archive")
    ok(log_link.is_visible(), "Supervisor navigation exposes the protected log archive route")
    log_denied = admin.goto(BASE + "/logs", wait_until="domcontentloaded")
    ok(log_denied is not None and log_denied.status == 403,
       "Front proxy keeps the log archive behind the intended H2C access-control boundary")
    admin_context.close()

    print("[5/5] GitBucket private repositories", flush=True)
    git_context = browser.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
    git = git_context.new_page()
    git.on("pageerror", lambda error: ERRORS.append(str(error)))
    go(git, GITBUCKET + "/signin", "GitBucket sign-in")
    ok("GitBucket" in git.title() or "GitBucket" in git.locator("body").inner_text(),
       "GitBucket login screen renders")
    form = git.locator("form").filter(has=git.locator('input[type="password"]')).first
    ok(form.count() == 1, "GitBucket native login form is present")
    username = form.locator('input[type="text"],input[type="email"]').first
    password = form.locator('input[type="password"]').first
    ok(username.count() == 1 and password.count() == 1, "GitBucket username and password fields are present")
    username.fill("root")
    password.fill("root")
    submit = form.locator('button[type="submit"],input[type="submit"]').first
    submit.click()
    git.wait_for_url(lambda url: urlparse(url).path == "/", timeout=15000)
    print("GITBUCKET_AFTER_LOGIN", repr(git.url), repr(git.title()),
          [cookie["name"] for cookie in git_context.cookies(GITBUCKET)],
          git.locator("body").inner_text()[:500], flush=True)
    caption_repo = git.goto(GITBUCKET + "/git/root/Caption-Portal", wait_until="domcontentloaded", timeout=30000)
    print("GITBUCKET_CAPTION_REPO_RESPONSE",
          caption_repo.status if caption_repo else None,
          repr(caption_repo.url if caption_repo else ""),
          repr(git.url), git.locator("body").inner_text()[:500], flush=True)
    ok(caption_repo is not None and caption_repo.status == 200,
       "Authenticated GitBucket Caption-Portal returns HTTP 200")
    ok(path_is(git, "/git/root/Caption-Portal"),
       "GitBucket opens the private Caption-Portal repository after sign-in")
    ok("Caption-Portal" in git.locator("body").inner_text(), "Caption-Portal repository page renders")
    ok(git.locator("a[href*='/git/root/Caption-Portal']").count() >= 1,
       "Caption-Portal repository navigation remains available")
    logservice_repo = go(git, GITBUCKET + "/git/root/Logservice", "Authenticated GitBucket Logservice")
    ok(path_is(git, "/git/root/Logservice"), "GitBucket opens the private Logservice repository after sign-in")
    ok("Logservice" in git.locator("body").inner_text(), "Logservice repository page renders")
    git_context.close()

    ok(not ERRORS, "No uncaught browser JavaScript errors")
    report = [
        "Caption independent desktop Chromium frontend review",
        "Viewport: 1440x1000",
        "Scope: portal login/operator dashboard/firewall and router inventory/support tickets/role boundaries; supervisor audit and log navigation; GitBucket login and private repository browsing",
        "The audit page was not screenshotted or read as text because it contains the Web checkpoint Flag.",
        "Only synthetic support-ticket data was submitted; no vulnerability payloads were used.",
        *["PASS: " + item for item in CHECKS],
        "Total checks: " + str(len(CHECKS)),
        "Result: PASS",
    ]
    (OUT / "caption-desktop-review-report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("CAPTION DESKTOP REVIEW PASS", len(CHECKS), "checks", flush=True)
    git_context.close()
    context.close()
    browser.close()
