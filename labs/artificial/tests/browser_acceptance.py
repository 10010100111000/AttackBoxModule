#!/usr/bin/env python3
"""Independent desktop Chromium review for Artificial's real model portal."""
import os
from pathlib import Path
from urllib.parse import urlparse

import tensorflow as tf
from playwright.sync_api import sync_playwright

BASE = os.environ.get("ARTIFICIAL_BASE_URL", "http://artificial.trytopwn.test").rstrip("/")
OUT = Path("artifacts")
OUT.mkdir(exist_ok=True)
CHECKS = []
ERRORS = []
USERNAME = "frontend_review"
EMAIL = "frontend_review@artificial.trytopwn.test"
PASSWORD = "frontend-review-temporary-password"
OTHER_USERNAME = "frontend_review_other"
OTHER_EMAIL = "frontend_review_other@artificial.trytopwn.test"
MODEL_NAME = "frontend-review-model.h5"


def ok(value, label):
    assert value, label
    CHECKS.append(label)
    print("PASS:", label, flush=True)


def path_is(page, expected):
    return urlparse(page.url).path == expected


def go(page, path, label):
    response = page.goto(BASE + path, wait_until="domcontentloaded", timeout=30000)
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
    ok(len(local) >= 1, label + " references a local stylesheet")
    for href in local:
        response = page.request.get(href, timeout=20000)
        ok(response.status == 200, label + " stylesheet loads")


def no_placeholders(page, label):
    count = page.locator('a[href="#"],a[href^="javascript:"]').count()
    ok(count == 0, label + " has no placeholder links")


def register(page, username, email, password, label):
    go(page, "/register", label + " registration")
    page.locator('input[name="username"]').fill(username)
    page.locator('input[name="email"]').fill(email)
    page.locator('input[name="password"]').fill(password)
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.get_by_role("button", name="Create account", exact=True).click()
    ok(path_is(page, "/dashboard"), label + " registration opens the dashboard")


def build_benign_model(destination, features=64):
    model = tf.keras.Sequential([
        tf.keras.layers.Input(shape=(features,)),
        tf.keras.layers.Dense(1, activation="linear"),
    ])
    model.save(str(destination), include_optimizer=False)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
    page = context.new_page()
    page.on("pageerror", lambda error: ERRORS.append(str(error)))

    print("[1/6] Public home and anonymous navigation", flush=True)
    go(page, "/", "Artificial public home")
    ok(page.title() == "Artificial Model Portal", "Home document title is correct")
    ok(page.get_by_role("heading", name="Artificial Intelligence Model Portal", exact=True).is_visible(),
       "Home portal heading is visible")
    nav = page.get_by_role("navigation", name="Main navigation")
    ok(nav.get_by_role("link", name="Home", exact=True).is_visible(), "Anonymous navigation exposes Home")
    ok(nav.get_by_role("link", name="Login", exact=True).is_visible(), "Anonymous navigation exposes Login")
    ok(nav.get_by_role("link", name="Register", exact=True).is_visible(), "Anonymous navigation exposes Register")
    ok(nav.get_by_role("link", name="Dashboard", exact=True).count() == 0, "Anonymous navigation hides Dashboard")
    ok(nav.get_by_role("link", name="Log out", exact=True).count() == 0, "Anonymous navigation hides Log out")
    ok(page.get_by_role("link", name="Create account", exact=True).is_visible(),
       "Anonymous home CTA opens registration")

    requirements = page.request.get(BASE + "/requirements.txt", timeout=20000)
    ok(requirements.status == 200 and "tensorflow-cpu==2.13.1" in requirements.text(),
       "Unlinked requirements endpoint exposes the pinned inference dependency")
    dockerfile = page.request.get(BASE + "/Dockerfile", timeout=20000)
    ok(dockerfile.status == 200 and "tensorflow-cpu==2.13.1" in dockerfile.text()
       and "python:3.8-slim" in dockerfile.text(),
       "Unlinked Dockerfile endpoint exposes the compatible model-building environment")
    assets(page, "Public home")
    layout(page, "Public home")
    no_placeholders(page, "Public home")
    shot(page, "artificial-home-desktop.png")

    canonical = page.request.get(BASE + "/guide?from=portal", headers={"Host": "unconfigured.example.test"}, max_redirects=0)
    ok(canonical.status == 302 and canonical.headers.get("location") == BASE + "/guide?from=portal",
       "Unknown host redirects to the configured lab domain with path and query intact")
    nav.get_by_role("link", name="User guide", exact=True).click()
    ok(page.get_by_role("heading", name="Model evaluation guide", exact=True).is_visible(),
       "Public navigation opens the model evaluation guide")
    ok("64 input features" in page.locator("main").inner_text(), "Guide explains the actual demonstration input")
    for href in set(page.locator('main a[href]').evaluate_all("nodes => nodes.map(a => a.getAttribute('href'))")):
        ok(page.request.get(BASE + href).status == 200, "Guide return/account link resolves: " + href)
    shot(page, "artificial-guide-desktop.png")
    page.get_by_role("link", name="Return to the portal", exact=True).click()
    ok(path_is(page, "/"), "Guide returns to the public portal")

    print("[2/6] Registration and duplicate-account feedback", flush=True)
    page.get_by_role("link", name="Register", exact=True).click()
    page.wait_for_url(lambda url: urlparse(url).path == "/register", timeout=10000)
    ok(page.get_by_role("heading", name="Create an account", exact=True).is_visible(),
       "Registration heading is visible")
    for name in ("username", "email", "password"):
        ok(page.locator('input[name="' + name + '"]').is_visible(),
           "Registration " + name + " field is visible")
    ok(page.locator('input[name="email"]').get_attribute("type") == "email",
       "Registration email field uses native email validation")
    ok(page.locator('input[name="password"]').get_attribute("type") == "password",
       "Registration password field is masked")
    assets(page, "Registration")
    layout(page, "Registration")
    shot(page, "artificial-register-desktop.png")

    page.locator('input[name="username"]').fill(USERNAME)
    page.locator('input[name="email"]').fill(EMAIL)
    page.locator('input[name="password"]').fill(PASSWORD)
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.get_by_role("button", name="Create account", exact=True).click()
    ok(path_is(page, "/dashboard"), "Valid registration redirects to the model dashboard")

    duplicate_context = browser.new_context(viewport={"width": 1440, "height": 1000})
    duplicate = duplicate_context.new_page()
    duplicate.on("pageerror", lambda error: ERRORS.append(str(error)))
    go(duplicate, "/register", "Duplicate-account")
    duplicate.locator('input[name="username"]').fill(USERNAME)
    duplicate.locator('input[name="email"]').fill(EMAIL)
    duplicate.locator('input[name="password"]').fill(PASSWORD)
    with duplicate.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        duplicate.get_by_role("button", name="Create account", exact=True).click()
    ok(path_is(duplicate, "/register"), "Duplicate registration stays on the registration page")
    ok("That account already exists." in duplicate.locator(".notice").inner_text(),
       "Duplicate registration displays a clear error")
    layout(duplicate, "Duplicate registration feedback")
    shot(duplicate, "artificial-register-duplicate-desktop.png")
    duplicate_context.close()

    print("[3/6] Dashboard, model upload and normal inference", flush=True)
    ok(page.get_by_role("heading", name="Model dashboard", exact=True).is_visible(),
       "Registered learner dashboard heading is visible")
    ok("Signed in as " + USERNAME in page.locator("main").inner_text(),
       "Dashboard identifies the authenticated learner")
    ok(page.get_by_text("No models uploaded yet.", exact=True).is_visible(),
       "New learner sees the empty model state")
    nav = page.get_by_role("navigation", name="Main navigation")
    ok(nav.get_by_role("link", name="Dashboard", exact=True).is_visible(),
       "Authenticated navigation exposes Dashboard")
    ok(nav.get_by_role("link", name="Log out", exact=True).is_visible(),
       "Authenticated navigation exposes Log out")
    ok(nav.get_by_role("link", name="Login", exact=True).count() == 0,
       "Authenticated navigation hides Login")
    ok(nav.get_by_role("link", name="Register", exact=True).count() == 0,
       "Authenticated navigation hides Register")
    upload = page.locator('form[action="/upload"]')
    ok(upload.count() == 1, "Dashboard exposes the native model upload form")
    ok(upload.locator('input[type="file"][name="model"]').is_visible(),
       "Dashboard exposes the HDF5 model file picker")
    ok(upload.locator('input[name="model"]').get_attribute("accept") == ".h5",
       "Model picker advertises the supported HDF5 format")
    assets(page, "Empty dashboard")
    layout(page, "Empty dashboard")
    no_placeholders(page, "Empty dashboard")
    shot(page, "artificial-dashboard-empty-desktop.png")

    page.goto(BASE + "/", wait_until="domcontentloaded")
    ok(page.get_by_role("link", name="Open dashboard", exact=True).is_visible(),
       "Authenticated home CTA opens the dashboard")
    ok(page.get_by_role("link", name="Create account", exact=True).count() == 0,
       "Authenticated home no longer advertises account creation")
    shot(page, "artificial-home-authenticated-desktop.png")

    model_path = OUT / MODEL_NAME
    build_benign_model(model_path)
    page.goto(BASE + "/dashboard", wait_until="domcontentloaded")
    page.locator('input[name="model"]').set_input_files(str(model_path))
    with page.expect_navigation(wait_until="domcontentloaded", timeout=60000):
        page.get_by_role("button", name="Upload model", exact=True).click()
    ok(path_is(page, "/dashboard"), "Valid HDF5 upload returns to the dashboard")
    ok(page.get_by_text(MODEL_NAME, exact=True).is_visible(),
       "Uploaded model appears in the learner's model list")
    evaluate_link = page.locator('a[href^="/predict/"]').filter(has_text="Evaluate")
    ok(evaluate_link.count() == 1, "Uploaded model exposes its Evaluate action")
    model_path_url = evaluate_link.get_attribute("href")
    model_id = model_path_url.rsplit("/", 1)[-1]
    shot(page, "artificial-dashboard-with-model-desktop.png")

    with page.expect_navigation(wait_until="domcontentloaded", timeout=60000):
        evaluate_link.click()
    ok(path_is(page, "/predict/" + model_id), "Evaluate opens the selected model prediction route")
    ok(page.get_by_role("heading", name="Prediction result", exact=True).is_visible(),
       "Prediction result heading is visible")
    ok(page.get_by_text("Model: " + MODEL_NAME, exact=True).is_visible(),
       "Prediction result identifies the uploaded model")
    ok(page.locator("pre").inner_text().strip() != "",
       "Normal model inference renders a non-empty prediction")
    assets(page, "Prediction result")
    layout(page, "Prediction result")
    shot(page, "artificial-prediction-desktop.png")
    page.get_by_role("link", name="Back", exact=True).click()
    page.wait_for_url(lambda url: urlparse(url).path == "/dashboard", timeout=10000)
    ok(page.get_by_text(MODEL_NAME, exact=True).is_visible(),
       "Uploaded model remains listed after viewing its prediction")

    print("[4/6] Invalid login and valid login", flush=True)
    auth_context = browser.new_context(viewport={"width": 1440, "height": 1000})
    auth = auth_context.new_page()
    auth.on("pageerror", lambda error: ERRORS.append(str(error)))
    go(auth, "/login", "Portal sign-in")
    ok(auth.get_by_role("heading", name="Sign in", exact=True).is_visible(),
       "Login heading is visible")
    ok(auth.locator('input[name="username"]').is_visible(), "Login username field is visible")
    ok(auth.locator('input[name="password"]').is_visible(), "Login password field is visible")
    assets(auth, "Login")
    layout(auth, "Login")
    shot(auth, "artificial-login-desktop.png")
    auth.locator('input[name="username"]').fill(USERNAME)
    auth.locator('input[name="password"]').fill("incorrect-password")
    with auth.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        auth.get_by_role("button", name="Login", exact=True).click()
    ok(path_is(auth, "/login"), "Invalid login remains on the sign-in page")
    ok("Invalid username or password." in auth.locator(".notice").inner_text(),
       "Invalid login displays a clear error")
    shot(auth, "artificial-login-error-desktop.png")
    auth.locator('input[name="username"]').fill(USERNAME)
    auth.locator('input[name="password"]').fill(PASSWORD)
    with auth.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        auth.get_by_role("button", name="Login", exact=True).click()
    ok(path_is(auth, "/dashboard"), "Valid login opens the learner dashboard")
    ok(page.get_by_text(MODEL_NAME, exact=True).is_visible(),
       "Original browser session retains its own uploaded model")
    ok(auth.get_by_text(MODEL_NAME, exact=True).is_visible(),
       "Reauthenticated learner can access the persisted model")
    auth_context.close()

    print("[5/6] Per-user model isolation", flush=True)
    other_context = browser.new_context(viewport={"width": 1440, "height": 1000})
    other = other_context.new_page()
    other.on("pageerror", lambda error: ERRORS.append(str(error)))
    register(other, OTHER_USERNAME, OTHER_EMAIL, PASSWORD, "Second learner")
    ok(other.get_by_role("heading", name="Model dashboard", exact=True).is_visible(),
       "Second learner dashboard opens")
    ok("Signed in as " + OTHER_USERNAME in other.locator("main").inner_text(),
       "Second dashboard identifies the second learner")
    ok(other.get_by_text("No models uploaded yet.", exact=True).is_visible(),
       "Second learner cannot see the first learner's model list")
    ok(other.get_by_text(MODEL_NAME, exact=True).count() == 0,
       "Uploaded model is not disclosed in another account's dashboard")
    assets(other, "Second learner dashboard")
    layout(other, "Second learner dashboard")
    shot(other, "artificial-dashboard-second-learner-desktop.png")
    denied = other.goto(BASE + "/predict/" + model_id, wait_until="domcontentloaded", timeout=30000)
    ok(denied is not None and denied.status == 404,
       "Direct prediction access to another learner's model returns HTTP 404")
    other_context.close()

    print("[6/6] Logout and protected-route enforcement", flush=True)
    page.get_by_role("link", name="Log out", exact=True).click()
    page.wait_for_url(lambda url: urlparse(url).path == "/", timeout=10000)
    ok(page.get_by_role("link", name="Login", exact=True).is_visible(),
       "Logout returns to anonymous navigation")
    ok(page.get_by_role("link", name="Register", exact=True).is_visible(),
       "Logout restores the registration link")
    protected = page.goto(BASE + "/dashboard", wait_until="domcontentloaded", timeout=30000)
    ok(protected is not None and path_is(page, "/login"),
       "Anonymous dashboard access redirects to sign-in")
    shot(page, "artificial-login-after-logout-desktop.png")

    # A mislabeled ordinary file must produce useful feedback, not a server traceback.
    go(page, "/login", "Sign in to check invalid-model feedback")
    page.locator('input[name="username"]').fill(USERNAME)
    page.locator('input[name="password"]').fill(PASSWORD)
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000):
        page.get_by_role("button", name="Login", exact=True).click()
    malformed_name = "invalid-review-model.h5"
    malformed = page.request.post(BASE + "/upload", multipart={
        "model": {"name": malformed_name, "mimeType": "application/x-hdf5", "buffer": b"This is not a model file."}
    })
    ok(malformed.status == 200, "Invalid-content model remains visible in its owner's workspace")
    go(page, "/dashboard", "Dashboard after invalid-content upload")
    row = page.locator("article").filter(has_text=malformed_name)
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000) as navigation:
        row.get_by_role("link", name="Evaluate", exact=True).click()
    ok(navigation.value.status == 422, "Invalid model receives a deliberate validation response")
    ok("This model cannot be evaluated." in page.locator("main").inner_text(),
       "Invalid model shows useful feedback without a server traceback")
    page.get_by_role("link", name="Back", exact=True).click()
    ok(path_is(page, "/dashboard"), "Invalid-model feedback returns to the dashboard")
    shot(page, "artificial-dashboard-after-invalid-model.png")

    wrong_shape = Path("wrong-shape-review.h5")
    build_benign_model(wrong_shape, features=1)
    page.request.post(BASE + "/upload", multipart={
        "model": {"name": wrong_shape.name, "mimeType": "application/x-hdf5", "buffer": wrong_shape.read_bytes()}
    })
    go(page, "/dashboard", "Dashboard after incompatible-model upload")
    with page.expect_navigation(wait_until="domcontentloaded", timeout=20000) as navigation:
        page.locator("article").filter(has_text=wrong_shape.name).get_by_role("link", name="Evaluate", exact=True).click()
    ok(navigation.value.status == 422, "Incompatible input dimensions receive readable validation feedback")
    ok("64 input features" in page.locator("main").inner_text(), "Incompatible model feedback explains the required input")

    ok(not ERRORS, "No uncaught browser JavaScript errors" + "; ".join(ERRORS))
    report = [
        "Artificial independent desktop Chromium frontend review",
        "Viewport: 1440x1000",
        "Scope: anonymous home, registration, duplicate registration, authenticated navigation, model dashboard, HDF5 upload, normal prediction, invalid/valid login, per-user model isolation and logout",
        "Only synthetic learner accounts and a benign HDF5 model were used.",
        "No exploit payloads, Flag values, privileged interfaces or mobile viewports were used.",
        *["PASS: " + item for item in CHECKS],
        "Total checks: " + str(len(CHECKS)),
        "Result: PASS",
    ]
    (OUT / "artificial-desktop-review-report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("ARTIFICIAL DESKTOP REVIEW PASS", len(CHECKS), "checks", flush=True)
    context.close()
    browser.close()
