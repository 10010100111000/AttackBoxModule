#!/usr/bin/env python3
"""Independent 1440x1000 desktop browser review for Oouch's two real web apps."""
import os
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import sync_playwright

CONSUMER = os.environ.get("OOUCH_CONSUMER_URL", "http://consumer.oouch.trytopwn.test:5000").rstrip("/")
AUTH = os.environ.get("OOUCH_AUTH_URL", "http://authorization.oouch.trytopwn.test:8000").rstrip("/")
OUT = Path("artifacts")
OUT.mkdir(parents=True, exist_ok=True)
CHECKS = []
PAGE_ERRORS = []
CONSUMER_USER = "frontend_review_consumer"
CONSUMER_EMAIL = "frontend-review-consumer@example.test"
AUTH_USER = "frontend_review_auth"
AUTH_EMAIL = "frontend-review-auth@example.test"
PASSWORD = "FrontendReview!2026"


def ok(value, label):
    assert value, label
    CHECKS.append(label)
    print("PASS:", label, flush=True)


def go(page, url, label):
    response = page.goto(url, wait_until="domcontentloaded", timeout=30000)
    ok(response is not None and response.status == 200,
       label + " returns HTTP 200")
    return response


def path_is(page, expected):
    return urlparse(page.url).path == expected


def shot(page, name):
    page.screenshot(path=str(OUT / name), full_page=True)


def layout(page, label):
    metrics = page.evaluate("""() => ({
        viewport: document.documentElement.clientWidth,
        document: document.documentElement.scrollWidth,
        body: document.body.scrollWidth
    })""")
    ok(metrics["document"] <= metrics["viewport"] + 4
       and metrics["body"] <= metrics["viewport"] + 4,
       label + " fits the 1440px desktop viewport")


def assets(page, label):
    links = page.locator('link[rel~="stylesheet"][href]').evaluate_all(
        "(nodes) => nodes.map(node => node.href)"
    )
    local = [href for href in links if urlparse(href).netloc == urlparse(page.url).netloc]
    ok(bool(local), label + " references a local stylesheet")
    for href in local:
        response = page.request.get(href, timeout=20000)
        ok(response.status == 200, label + " stylesheet loads")


def no_placeholders(page, label):
    count = page.locator('a[href="#"],a[href^="javascript:"]').count()
    ok(count == 0, label + " has no placeholder links")


def submit_and_wait(page, selector, label):
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.locator(selector).click()
    ok(True, label)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000},
                                  device_scale_factor=1)
    page = context.new_page()
    page.on("pageerror", lambda error: PAGE_ERRORS.append(str(error)))

    print("[1/7] Consumer public home and navigation", flush=True)
    go(page, CONSUMER + "/", "Consumer public home")
    ok(page.title() == "Oouch Community", "Consumer home document title is correct")
    ok(page.get_by_role("heading", name="Oouch Community", exact=True).is_visible(),
       "Consumer home heading is visible")
    nav = page.locator(".topbar nav")
    ok(nav.get_by_role("link", name="About", exact=True).is_visible(),
       "Anonymous Consumer navigation exposes About")
    ok(nav.get_by_role("link", name="Sign in", exact=True).is_visible(),
       "Anonymous Consumer navigation exposes Sign in")
    ok(nav.get_by_role("link", name="Register", exact=True).is_visible(),
       "Anonymous Consumer navigation exposes Register")
    ok(nav.get_by_role("link", name="Profile", exact=True).count() == 0,
       "Anonymous Consumer navigation hides Profile")
    assets(page, "Consumer home")
    layout(page, "Consumer home")
    no_placeholders(page, "Consumer home")
    shot(page, "oouch-consumer-home-desktop.png")

    print("[2/7] Consumer About, registration and duplicate-account feedback", flush=True)
    go(page, CONSUMER + "/about", "Consumer About page")
    ok(page.get_by_role("heading", name="About Oouch", exact=True).is_visible(),
       "Consumer About heading is visible")
    assets(page, "Consumer About")
    layout(page, "Consumer About")
    no_placeholders(page, "Consumer About")
    shot(page, "oouch-consumer-about-desktop.png")

    go(page, CONSUMER + "/register", "Consumer registration page")
    ok(page.get_by_role("heading", name="Create an account", exact=True).is_visible(),
       "Consumer registration heading is visible")
    for name in ("username", "email", "password"):
        ok(page.locator('input[name="' + name + '"]').is_visible(),
           "Consumer registration " + name + " field is visible")
    ok(page.locator('input[name="email"]').get_attribute("type") == "email",
       "Consumer email field uses native email validation")
    ok(page.locator('input[name="password"]').get_attribute("type") == "password",
       "Consumer password field is masked")
    ok(page.locator('input[name="csrf_token"]').count() == 1,
       "Consumer registration includes its CSRF token")
    assets(page, "Consumer registration")
    layout(page, "Consumer registration")
    shot(page, "oouch-consumer-register-desktop.png")

    page.locator('input[name="username"]').fill(CONSUMER_USER)
    page.locator('input[name="email"]').fill(CONSUMER_EMAIL)
    page.locator('input[name="password"]').fill(PASSWORD)
    submit_and_wait(page, 'input[type="submit"]', "Consumer registration submits")
    ok(path_is(page, "/login"), "Consumer registration redirects to sign-in")
    ok("Your account has been created." in page.locator(".messages").inner_text(),
       "Consumer registration displays its confirmation")

    go(page, CONSUMER + "/register", "Consumer duplicate registration")
    page.locator('input[name="username"]').fill(CONSUMER_USER)
    page.locator('input[name="email"]').fill(CONSUMER_EMAIL)
    page.locator('input[name="password"]').fill(PASSWORD)
    submit_and_wait(page, 'input[type="submit"]', "Consumer duplicate registration submits")
    ok(path_is(page, "/register"), "Duplicate Consumer registration remains on the form")
    ok("That username is already registered." in page.locator(".messages").inner_text(),
       "Duplicate Consumer registration displays a clear error")
    layout(page, "Consumer duplicate registration")
    shot(page, "oouch-consumer-register-duplicate-desktop.png")

    print("[3/7] Consumer login, profile, OAuth and contact", flush=True)
    go(page, CONSUMER + "/login", "Consumer sign-in page")
    ok(page.get_by_role("heading", name="Sign in", exact=True).is_visible(),
       "Consumer sign-in heading is visible")
    page.locator('input[name="username"]').fill(CONSUMER_USER)
    page.locator('input[name="password"]').fill("incorrect-password")
    submit_and_wait(page, 'input[type="submit"]', "Invalid Consumer login submits")
    ok(path_is(page, "/login"), "Invalid Consumer login remains on sign-in")
    ok("The supplied credentials were not accepted." in page.locator(".messages").inner_text(),
       "Invalid Consumer login displays a clear error")
    page.locator('input[name="username"]').fill(CONSUMER_USER)
    page.locator('input[name="password"]').fill(PASSWORD)
    submit_and_wait(page, 'input[type="submit"]', "Valid Consumer login submits")
    ok(path_is(page, "/profile"), "Valid Consumer login opens the profile")
    ok(page.get_by_role("heading", name="Hello " + CONSUMER_USER + "!", exact=True).is_visible(),
       "Consumer profile identifies the signed-in member")
    nav = page.locator(".topbar nav")
    for name in ("Profile", "OAuth", "Contact", "Sign out"):
        ok(nav.get_by_role("link", name=name, exact=True).is_visible(),
           "Authenticated Consumer navigation exposes " + name)
    ok(nav.get_by_role("link", name="Documents", exact=True).count() == 0,
       "Ordinary Consumer navigation hides administrator Documents")
    assets(page, "Consumer profile")
    layout(page, "Consumer profile")
    no_placeholders(page, "Consumer profile")
    shot(page, "oouch-consumer-profile-desktop.png")

    go(page, CONSUMER + "/oauth", "Consumer OAuth page")
    ok(page.get_by_role("heading", name="Connected identity", exact=True).is_visible(),
       "Consumer OAuth heading is visible")
    ok(page.get_by_role("link", name="Connect account", exact=True).is_visible(),
       "Consumer OAuth page exposes account connection")
    ok(page.get_by_role("link", name="Sign in with an authorization account", exact=True).is_visible(),
       "Consumer OAuth page exposes authorization sign-in")
    assets(page, "Consumer OAuth")
    layout(page, "Consumer OAuth")
    shot(page, "oouch-consumer-oauth-desktop.png")

    go(page, CONSUMER + "/contact", "Consumer Contact page")
    ok(page.get_by_role("heading", name="Contact the administrator", exact=True).is_visible(),
       "Consumer Contact heading is visible")
    ok(page.locator('textarea[name="textfield"]').is_visible(),
       "Consumer Contact message field is visible")
    page.locator('textarea[name="textfield"]').fill(
        "Synthetic desktop frontend review message. No links or customer data."
    )
    submit_and_wait(page, 'input[type="submit"]', "Consumer Contact form submits")
    ok(path_is(page, "/contact"), "Consumer Contact returns to its form")
    ok("Your message has been forwarded" in page.locator(".messages").inner_text(),
       "Consumer Contact displays its confirmation")
    assets(page, "Consumer Contact")
    layout(page, "Consumer Contact")
    shot(page, "oouch-consumer-contact-desktop.png")

    # Do not screenshot or inspect the administrator Documents page: it contains
    # the Web checkpoint Flag. Verify only that a normal member is redirected.
    page.goto(CONSUMER + "/documents", wait_until="domcontentloaded", timeout=30000)
    ok(path_is(page, "/profile"),
       "Ordinary Consumer member is redirected away from administrator Documents")
    ok(page.get_by_role("heading", name="Hello " + CONSUMER_USER + "!", exact=True).is_visible(),
       "Documents denial returns the member to their profile")
    page.get_by_role("link", name="Sign out", exact=True).click()
    page.wait_for_url(lambda url: urlparse(page.url).path == "/", timeout=15000)
    nav = page.locator(".topbar nav")
    ok(nav.get_by_role("link", name="Sign in", exact=True).is_visible(),
       "Consumer logout restores anonymous Sign in navigation")
    ok(nav.get_by_role("link", name="Register", exact=True).is_visible(),
       "Consumer logout restores anonymous Register navigation")
    protected = page.goto(CONSUMER + "/profile", wait_until="domcontentloaded", timeout=30000)
    ok(path_is(page, "/login"), "Anonymous Consumer profile access redirects to sign-in")
    ok(protected is not None, "Consumer protected-route redirect has an HTTP response")

    print("[4/7] Authorization public home, registration and profile", flush=True)
    go(page, AUTH + "/", "Authorization public home")
    ok(page.title() == "Oouch Authorization", "Authorization home document title is correct")
    ok(page.get_by_role("heading", name="Oouch Authorization Server", exact=True).is_visible(),
       "Authorization home heading is visible")
    auth_nav = page.locator("header nav")
    ok(auth_nav.get_by_role("link", name="Create account", exact=True).is_visible(),
       "Anonymous Authorization navigation exposes Create account")
    ok(auth_nav.get_by_role("link", name="Sign in", exact=True).is_visible(),
       "Anonymous Authorization navigation exposes Sign in")
    ok(auth_nav.get_by_role("link", name="Profile", exact=True).count() == 0,
       "Anonymous Authorization navigation hides Profile")
    ok(auth_nav.get_by_role("link", name="Applications", exact=True).count() == 0,
       "Anonymous Authorization navigation hides Applications")
    ok(auth_nav.get_by_role("link", name="Sign out", exact=True).count() == 0,
       "Anonymous Authorization navigation hides Sign out")
    assets(page, "Authorization home")
    layout(page, "Authorization home")
    no_placeholders(page, "Authorization home")
    shot(page, "oouch-authorization-home-desktop.png")

    go(page, AUTH + "/register/", "Authorization registration page")
    ok(page.get_by_role("heading", name="Create an authorization account", exact=True).is_visible(),
       "Authorization registration heading is visible")
    for name in ("username", "email", "password", "ssh_host", "ssh_username"):
        ok(page.locator('input[name="' + name + '"]').is_visible(),
           "Authorization registration " + name + " field is visible")
    ok(page.locator('input[name="password"]').get_attribute("type") == "password",
       "Authorization password field is masked")
    ok(page.locator('input[name="email"]').get_attribute("type") == "email",
       "Authorization email field uses native email validation")
    assets(page, "Authorization registration")
    layout(page, "Authorization registration")
    shot(page, "oouch-authorization-register-desktop.png")
    page.locator('input[name="username"]').fill(AUTH_USER)
    page.locator('input[name="email"]').fill(AUTH_EMAIL)
    page.locator('input[name="password"]').fill(PASSWORD)
    page.locator('input[name="ssh_host"]').fill("review.example.test")
    page.locator('input[name="ssh_username"]').fill("review-user")
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.get_by_role("button", name="Register", exact=True).click()
    ok(path_is(page, "/profile/"), "Authorization registration opens the profile")
    ok(page.get_by_role("heading", name="Account profile", exact=True).is_visible(),
       "Authorization profile heading is visible")
    auth_nav = page.locator("header nav")
    ok(auth_nav.get_by_role("link", name="Profile", exact=True).is_visible(),
       "Authenticated Authorization navigation exposes Profile")
    ok(auth_nav.get_by_role("link", name="Sign out", exact=True).is_visible(),
       "Authenticated Authorization navigation exposes Sign out")
    ok(auth_nav.get_by_role("link", name="Applications", exact=True).count() == 0,
       "Regular Authorization member navigation hides Applications")
    assets(page, "Authorization profile")
    layout(page, "Authorization profile")
    no_placeholders(page, "Authorization profile")
    shot(page, "oouch-authorization-profile-desktop.png")

    print("[5/7] Authorization profile persistence and role boundaries", flush=True)
    page.locator('input[name="first_name"]').fill("Frontend")
    page.locator('input[name="last_name"]').fill("Review")
    page.locator('input[name="email"]').fill(AUTH_EMAIL)
    page.locator('input[name="ssh_host"]').fill("updated-review.example.test")
    page.locator('input[name="ssh_username"]').fill("updated-review-user")
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.get_by_role("button", name="Save profile", exact=True).click()
    ok(page.locator('input[name="first_name"]').input_value() == "Frontend",
       "Authorization profile first name persists")
    ok(page.locator('input[name="last_name"]').input_value() == "Review",
       "Authorization profile last name persists")
    ok(page.locator('input[name="ssh_host"]').input_value() == "updated-review.example.test",
       "Authorization profile SSH host persists")
    ok(page.locator('input[name="ssh_username"]').input_value() == "updated-review-user",
       "Authorization profile SSH username persists")

    admin_list = page.goto(AUTH + "/oauth/applications/", wait_until="domcontentloaded", timeout=30000)
    ok(admin_list is not None and admin_list.status == 401,
       "Regular Authorization member cannot open the administrator application list")
    ok("Authentication required" in page.locator("body").inner_text(),
       "Administrator application-list denial is explicit")
    developer_registration = page.goto(AUTH + "/oauth/applications/register/",
                                       wait_until="domcontentloaded", timeout=30000)
    ok(developer_registration is not None and developer_registration.status == 401,
       "Regular Authorization member cannot open developer application registration")
    go(page, AUTH + "/profile/", "Authorization profile after role checks")
    ok(page.get_by_role("heading", name="Account profile", exact=True).is_visible(),
       "Authorization profile remains available after role denials")

    print("[6/7] Authorization invalid login, valid login and logout", flush=True)
    page.get_by_role("link", name="Sign out", exact=True).click()
    page.wait_for_url(lambda url: urlparse(page.url).path == "/", timeout=15000)
    auth_nav = page.locator("header nav")
    ok(auth_nav.get_by_role("link", name="Sign in", exact=True).is_visible(),
       "Authorization logout restores Sign in navigation")
    ok(auth_nav.get_by_role("link", name="Create account", exact=True).is_visible(),
       "Authorization logout restores Create account navigation")
    go(page, AUTH + "/login/", "Authorization sign-in page")
    ok(page.get_by_role("heading", name="Sign in", exact=True).is_visible(),
       "Authorization sign-in heading is visible")
    page.locator('input[name="username"]').fill(AUTH_USER)
    page.locator('input[name="password"]').fill("incorrect-password")
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.get_by_role("button", name="Sign in", exact=True).click()
    ok(path_is(page, "/login/"), "Invalid Authorization login remains on sign-in")
    ok(page.locator(".error").is_visible(),
       "Invalid Authorization login displays clear feedback")
    page.locator('input[name="username"]').fill(AUTH_USER)
    page.locator('input[name="password"]').fill(PASSWORD)
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.get_by_role("button", name="Sign in", exact=True).click()
    ok(path_is(page, "/profile/"), "Valid Authorization login opens the profile")
    ok(page.get_by_role("heading", name="Account profile", exact=True).is_visible(),
       "Reauthenticated Authorization profile is visible")
    page.get_by_role("link", name="Sign out", exact=True).click()
    page.wait_for_url(lambda url: urlparse(page.url).path == "/", timeout=15000)
    protected = page.goto(AUTH + "/profile/", wait_until="domcontentloaded", timeout=30000)
    ok(path_is(page, "/login/"), "Anonymous Authorization profile access redirects to sign-in")
    ok(protected is not None, "Authorization protected-route redirect has an HTTP response")

    print("[7/7] Normal cross-host account connection and OAuth sign-in", flush=True)
    # Use only the two ordinary synthetic accounts created above. Exercise the
    # real consent screen and callback, preserving both apps' authentication.
    page.locator('input[name="username"]').fill(AUTH_USER)
    page.locator('input[name="password"]').fill(PASSWORD)
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.get_by_role("button", name="Sign in", exact=True).click()
    ok(path_is(page, "/profile/"), "Authorization member signs in for account connection")

    go(page, CONSUMER + "/login", "Consumer sign-in before account connection")
    page.locator('input[name="username"]').fill(CONSUMER_USER)
    page.locator('input[name="password"]').fill(PASSWORD)
    submit_and_wait(page, 'input[type="submit"]', "Consumer member signs in for account connection")
    go(page, CONSUMER + "/oauth", "Consumer account connection entry")
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.get_by_role("link", name="Connect account", exact=True).click()
    authorization_url = urlparse(page.url)
    ok(authorization_url.netloc == urlparse(AUTH).netloc,
       "Account connection reaches the configured Authorization host")
    callback = parse_qs(authorization_url.query).get("redirect_uri", [])
    ok(callback == [CONSUMER + "/oauth/connect/token"],
       "Consent uses the configured Consumer callback URI")
    consent = page.locator('input[name="allow"]')
    ok(consent.is_visible(), "Real Authorization consent is required")
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        consent.click()
    ok(page.url == CONSUMER + "/profile", "Consent returns to the Consumer profile")
    ok("The authorization account has been connected." in page.locator(".messages").inner_text(),
       "Consumer confirms the completed account connection")
    ok(page.get_by_text(AUTH_USER, exact=True).is_visible(),
       "Consumer profile displays the linked synthetic Authorization identity")
    shot(page, "oouch-linked-profile-desktop.png")

    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.get_by_role("link", name="Sign out", exact=True).click()
    page.goto(CONSUMER + "/oauth/login", wait_until="domcontentloaded", timeout=30000)
    # The provider can ask for consent again or reuse the existing grant.
    if page.locator('input[name="allow"]').count():
        ok(urlparse(page.url).netloc == urlparse(AUTH).netloc,
           "OAuth sign-in consent stays on the Authorization host")
        with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
            page.locator('input[name="allow"]').click()
    ok(page.url == CONSUMER + "/profile", "OAuth sign-in completes on the Consumer host")
    ok(page.get_by_role("heading", name="Hello " + CONSUMER_USER + "!", exact=True).is_visible(),
       "OAuth sign-in restores the connected Consumer member")
    ok(all(not cookie["domain"].endswith(".htb") for cookie in context.cookies()),
       "Normal sessions use only the configured test-domain cookie hosts")
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.get_by_role("link", name="Sign out", exact=True).click()
    go(page, AUTH + "/profile/", "Authorization session remains independent")
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.get_by_role("link", name="Sign out", exact=True).click()

    ok(not PAGE_ERRORS, "No uncaught browser JavaScript errors: " + "; ".join(PAGE_ERRORS))
    report = [
        "Oouch independent desktop Chromium frontend review",
        "Viewport: 1440x1000",
        "Scope: Consumer public pages, registration/duplicate feedback, login/logout, profile, OAuth landing, contact, member/admin navigation and access boundary; Authorization home, registration, login/logout, profile persistence and administrator/developer role boundaries; real cross-host consent, account connection and subsequent OAuth sign-in.",
        "Only synthetic accounts and synthetic contact content were used.",
        "The administrator Documents page was never loaded, read, or screenshotted because it contains the Web checkpoint Flag.",
        "No vulnerability payloads, Flag values, mobile viewports, or production credentials were used.",
        *["PASS: " + item for item in CHECKS],
        "Total checks: " + str(len(CHECKS)),
        "Result: PASS",
    ]
    (OUT / "oouch-desktop-review-report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("OOUCH DESKTOP REVIEW PASS", len(CHECKS), "checks", flush=True)
    context.close()
    browser.close()
