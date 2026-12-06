#!/usr/bin/env python3
"""Desktop Chromium acceptance for Cat's player-facing PHP application."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("CAT_BASE_URL", "http://cat.trytopwn.test").rstrip("/")
ADMIN_USERNAME = os.environ.get("CAT_ADMIN_USERNAME", "axel")
ADMIN_PASSWORD = os.environ["CAT_ADMIN_PASSWORD"]
CAT_IMAGE = Path("cat1.jpg")
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def image_loaded(page, selector):
    image = page.locator(selector)
    require(image.count() == 1, f"Missing image: {selector}")
    require(image.evaluate("(node) => node.complete && node.naturalWidth > 0"),
            f"Image did not load: {selector}")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    page_errors = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))

    try:
        response = page.goto(BASE + "/", wait_until="networkidle", timeout=30000)
        require(response is not None and response.status == 200, "Home did not load")
        require(page.title() == "Best Cat Competition", "Home title is incorrect")
        require(page.get_by_role("heading", name="Welcome to the Best Cat Competition").is_visible(),
                "Home heading is missing")
        nav = page.locator(".navbar")
        for label, href in {
            "Home": "/", "Vote": "/vote.php", "Contest": "/contest.php",
            "Winners": "/winners.php", "Join": "/join.php",
        }.items():
            link = nav.get_by_role("link", name=label, exact=True)
            require(link.count() == 1 and link.get_attribute("href") == href,
                    f"Home navigation is incorrect: {label}")
        css = page.request.get(BASE + "/css/styles.css")
        require(css.status == 200 and len(css.body()) > 1000, "Local stylesheet did not load")
        page.screenshot(path=str(ARTIFACTS / "cat-home-desktop.png"), full_page=True)

        page.get_by_role("link", name="Vote", exact=True).click()
        require(page.url.endswith("/vote.php"), "Vote navigation failed")
        require(page.get_by_text("Voting is currently closed", exact=False).is_visible(),
                "Closed voting notice is missing")
        require(page.locator(".vote-button").count() == 3, "Vote cards are missing")
        for index in range(3):
            require(page.locator(".vote-button").nth(index).is_disabled(),
                    "Closed voting exposes an active Vote control")
            image_loaded(page, f".cat-gallery .cat:nth-child({index + 1}) img")
        page.screenshot(path=str(ARTIFACTS / "cat-vote-desktop.png"), full_page=True)

        page.get_by_role("link", name="Winners", exact=True).click()
        require(page.url.endswith("/winners.php"), "Winners navigation failed")
        for index, name in enumerate(("Misti", "Nixie", "JohnCuack"), start=1):
            require(page.locator(f"#cat-name-{index}").inner_text() == name,
                    f"Winner {index} is missing")
            image_loaded(page, f"#cat-image-{index}")
        page.screenshot(path=str(ARTIFACTS / "cat-winners-desktop.png"), full_page=True)

        page.get_by_role("link", name="Contest", exact=True).click()
        require(page.url.endswith("/join.php"), "Unauthenticated Contest route was not gated")
        register_card = page.locator(".card.register")
        login_card = page.locator(".card.login")
        require(register_card.is_visible() and not login_card.is_visible(),
                "Initial registration state is incorrect")
        page.locator("#toggleForm").click()
        require(not register_card.is_visible() and login_card.is_visible(),
                "First click did not switch to Login")
        page.screenshot(path=str(ARTIFACTS / "cat-login-desktop.png"), full_page=True)
        page.locator("#toggleForm").click()
        require(register_card.is_visible() and not login_card.is_visible(),
                "Toggle did not return to Register")

        username = "frontend-review"
        email = "frontend-review@trytopwn.test"
        password = "CatFrontendReview!2026"
        page.locator("#username").fill(username)
        page.locator("#email").fill(email)
        page.locator("#password").fill(password)
        page.locator('#registerForm input[name="registerForm"]').click()
        require(page.get_by_text("Registration successful!", exact=True).is_visible(),
                "Registration success state is missing")
        page.screenshot(path=str(ARTIFACTS / "cat-registration-desktop.png"), full_page=True)

        page.locator("#username").fill(username)
        page.locator("#email").fill(email)
        page.locator("#password").fill(password)
        page.locator('#registerForm input[name="registerForm"]').click()
        require(page.get_by_text("Error: Username or email already exists.", exact=True).is_visible(),
                "Duplicate registration did not show an error")

        page.locator("#toggleForm").click()
        page.locator("#loginUsername").fill(username)
        page.locator("#loginPassword").fill("incorrect-password")
        page.locator('#loginForm input[name="loginForm"]').click()
        require(page.get_by_text("Incorrect username or password.", exact=True).is_visible(),
                "Invalid login did not show an error")
        page.locator("#toggleForm").click()
        page.locator("#loginUsername").fill(username)
        page.locator("#loginPassword").fill(password)
        page.locator('#loginForm input[name="loginForm"]').click()
        require(page.url == BASE + "/", "Valid login did not return Home")
        require(page.locator('.navbar a[href="/logout.php"]').count() == 1,
                "Authenticated navigation is missing Logout")

        page.get_by_role("link", name="Contest", exact=True).click()
        require(page.url.endswith("/contest.php"), "Authenticated Contest route failed")
        form = page.locator('form[enctype="multipart/form-data"]')
        require(form.count() == 1, "Contest form is missing")
        for field in ("cat_name", "age", "birthdate", "weight"):
            require(form.locator(f"#{field}").count() == 1, f"Missing contest field: {field}")

        def submit_cat(name):
            page.locator("#cat_name").fill(name)
            page.locator("#age").fill("3")
            page.locator("#birthdate").fill("2021-01-01")
            page.locator("#weight").fill("4.20")
            page.locator("#cat_photo").set_input_files(str(CAT_IMAGE))
            with page.expect_response(
                lambda item: item.url.endswith("/contest.php") and item.request.method == "POST"
            ) as result:
                form.locator('input[type="submit"]').click()
            require(result.value.status == 200, "Contest POST failed")
            require(page.get_by_text("Cat has been successfully sent for inspection.", exact=True).is_visible(),
                    f"Cat submission did not persist: {name}")

        submit_cat("FrontendReviewReject")
        submit_cat("FrontendReviewAccept")
        page.screenshot(path=str(ARTIFACTS / "cat-contest-desktop.png"), full_page=True)

        page.locator('.navbar a[href="/logout.php"]').click()
        page.goto(BASE + "/join.php", wait_until="networkidle")
        page.locator("#toggleForm").click()
        page.locator("#loginUsername").fill(ADMIN_USERNAME)
        page.locator("#loginPassword").fill(ADMIN_PASSWORD)
        page.locator('#loginForm input[name="loginForm"]').click()
        require(page.url == BASE + "/", "Administrator login failed")
        page.get_by_role("link", name="Admin", exact=True).click()
        require(page.url.endswith("/admin.php"), "Admin navigation failed")
        reject_card = page.locator(".cat-card").filter(has_text="FrontendReviewReject")
        accept_card = page.locator(".cat-card").filter(has_text="FrontendReviewAccept")
        require(reject_card.count() == 1 and accept_card.count() == 1,
                "Submitted cats are missing from the review queue")
        reject_card.get_by_role("button", name="View").click()
        require(page.url.startswith(BASE + "/view_cat.php?cat_id="), "Cat detail route failed")
        require(page.get_by_role("heading", name="Cat Details: FrontendReviewReject").is_visible(),
                "Cat detail heading is missing")
        require(username in page.locator(".cat-info").inner_text(), "Cat owner is missing")
        image_loaded(page, ".cat-photo")
        page.screenshot(path=str(ARTIFACTS / "cat-detail-desktop.png"), full_page=True)

        page.goto(BASE + "/admin.php", wait_until="networkidle")
        reject_card = page.locator(".cat-card").filter(has_text="FrontendReviewReject")
        page.once("dialog", lambda dialog: dialog.accept())
        with page.expect_response(
            lambda item: item.url.endswith("/delete_cat.php") and item.request.method == "POST"
        ) as rejected:
            reject_card.get_by_role("button", name="Reject").click()
        require(rejected.value.status == 200, "Reject action failed")
        page.wait_for_function(
            "() => !Array.from(document.querySelectorAll('.cat-card')).some(card => card.innerText.includes('FrontendReviewReject'))",
            timeout=15000)

        accept_card = page.locator(".cat-card").filter(has_text="FrontendReviewAccept")
        require(accept_card.count() == 1, "Remaining cat disappeared before acceptance")
        page.once("dialog", lambda dialog: dialog.accept())
        with page.expect_response(
            lambda item: item.url.endswith("/accept_cat.php") and item.request.method == "POST"
        ) as accepted:
            accept_card.get_by_role("button", name="Accept").click()
        require(accepted.value.status == 200, "Accept action failed")
        page.wait_for_function(
            "() => !Array.from(document.querySelectorAll('.cat-card')).some(card => card.innerText.includes('FrontendReviewAccept'))",
            timeout=15000)
        require(page.get_by_role("status").get_by_text("No cats are waiting for review.").is_visible(),
                "Empty admin queue state is missing")
        page.screenshot(path=str(ARTIFACTS / "cat-admin-empty-desktop.png"), full_page=True)

        page.locator('.navbar a[href="/logout.php"]').click()
        page.goto(BASE + "/admin.php", wait_until="networkidle")
        require(page.url.endswith("/join.php"), "Unauthenticated user can access Admin")
        require(not page_errors, "Uncaught browser errors: " + "; ".join(page_errors))
        print("PASS: desktop routes, assets, closed voting, winners, registration/login, contest upload, admin detail/reject/accept, empty state and access control")
    finally:
        browser.close()
