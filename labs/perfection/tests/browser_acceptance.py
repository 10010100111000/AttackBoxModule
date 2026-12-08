#!/usr/bin/env python3
"""Desktop Chromium acceptance for Perfection's real Sinatra calculator UI."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("TARGET_URL", "http://perfection-ci:80").rstrip("/")
ARTIFACTS = Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def screenshot(page, name):
    page.screenshot(path=str(ARTIFACTS / name), full_page=True)


def fill_calculator(page, categories, grades, weights):
    for index in range(5):
        row = index + 1
        page.locator(f"#category{row}").fill(categories[index])
        page.locator(f"#grade{row}").fill(str(grades[index]))
        page.locator(f"#weight{row}").fill(str(weights[index]))


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()
    page_errors = []
    page.on("pageerror", lambda error: page_errors.append(str(error)))

    try:
        response = page.goto(BASE + "/", wait_until="networkidle", timeout=30000)
        require(response is not None and response.status == 200, "Home page did not load")
        require(page.title() == "Perfection | Weighted Grade Calculator", "Home title is incorrect")
        require(page.get_by_role("heading", name="Weighted Grade Calculator", exact=True).is_visible(),
                "Home hero heading is missing")
        nav = page.locator("nav[aria-label='Main navigation']")
        expected_nav = {
            "Home": "/",
            "About": "/about",
            "Weighted Grade Calculator": "/weighted-grade",
        }
        for label, href in expected_nav.items():
            link = nav.get_by_role("link", name=label, exact=True)
            require(link.count() == 1 and link.get_attribute("href") == href,
                    f"Home navigation is incorrect: {label}")
        require(page.get_by_role("link", name="Open calculator", exact=True).get_attribute("href") ==
                "/weighted-grade", "Primary calculator CTA is incorrect")
        require(page.locator('a[href="#"]').count() == 0, "Home contains a dead placeholder link")
        css = page.request.get(BASE + "/css/style.css")
        require(css.status == 200 and "text/css" in css.headers.get("content-type", "").lower(),
                "Local stylesheet did not load")
        require(len(css.body()) > 1000, "Local stylesheet is unexpectedly empty")
        screenshot(page, "perfection-home-desktop.png")

        # About is a real separate route and links back to the calculator.
        nav.get_by_role("link", name="About", exact=True).click()
        require(page.url.endswith("/about"), "About navigation failed")
        require(page.title() == "Perfection | About", "About title is incorrect")
        require(page.get_by_role("heading", name="Making academic progress easier to understand.").is_visible(),
                "About page heading is missing")
        require(page.get_by_role("link", name="Go to the calculator", exact=True).get_attribute("href") ==
                "/weighted-grade", "About calculator CTA is incorrect")
        screenshot(page, "perfection-about-desktop.png")

        # The actual five-row calculator form, labels and field constraints.
        page.get_by_role("link", name="Go to the calculator", exact=True).click()
        require(page.url.endswith("/weighted-grade"), "About-to-calculator navigation failed")
        require(page.title() == "Perfection | Weighted Grade Calculator", "Calculator title is incorrect")
        require(page.get_by_role("heading", name="Weighted Grade Calculator", exact=True).is_visible(),
                "Calculator heading is missing")
        form = page.locator("form.calculator")
        require(form.count() == 1, "Calculator form is missing")
        require(form.get_attribute("action") == "/weighted-grade-calc", "Calculator form action is incorrect")
        require((form.get_attribute("method") or "").lower() == "post", "Calculator form method is incorrect")
        require(form.locator(".form-row").count() == 5, "Calculator must expose exactly five rows")
        for index in range(1, 6):
            for field in ("category", "grade", "weight"):
                control = form.locator(f"#{field}{index}")
                require(control.count() == 1 and control.is_visible(),
                        f"Calculator field is missing: {field}{index}")
                require(control.get_attribute("name") == f"{field}{index}",
                        f"Calculator field name is incorrect: {field}{index}")
        require(form.get_by_role("button", name="Calculate", exact=True).is_visible(),
                "Calculate action is missing")
        screenshot(page, "perfection-calculator-empty-desktop.png")

        # A normal five-category calculation must render a real result.
        fill_calculator(
            page,
            ["Mathematics", "Literature", "Physics", "N/A", "N/A"],
            [80, 100, 93, 0, 0],
            [25, 55, 20, 0, 0],
        )
        with page.expect_navigation(wait_until="networkidle", timeout=20000):
            form.get_by_role("button", name="Calculate", exact=True).click()
        require(page.url.endswith("/weighted-grade-calc"), "Calculation did not return its result page")
        require(page.title() == "Perfection | Calculation Results", "Calculation result title is incorrect")
        require(page.get_by_role("heading", name="Your results", exact=True).is_visible(),
                "Calculation result heading is missing")
        result_text = page.locator(".result-panel").inner_text()
        require("Your total grade is 93%" in result_text, "Weighted total is incorrect")
        for category in ("Mathematics", "Literature", "Physics"):
            require(category in result_text, f"Result is missing category: {category}")
        require(page.get_by_role("link", name="Calculate another result", exact=True).get_attribute("href") ==
                "/weighted-grade", "Result page retry navigation is incorrect")
        screenshot(page, "perfection-calculation-result-desktop.png")

        # Invalid total weights produce a visible validation message, not a fake success.
        page.get_by_role("link", name="Calculate another result", exact=True).click()
        fill_calculator(
            page,
            ["Mathematics", "Literature", "Physics", "History", "N/A"],
            [80, 100, 93, 70, 0],
            [25, 55, 20, 10, 0],
        )
        with page.expect_navigation(wait_until="networkidle", timeout=20000):
            page.locator("form.calculator").get_by_role("button", name="Calculate", exact=True).click()
        invalid_weight_result = page.locator(".result-panel").inner_text()
        screenshot(page, "perfection-invalid-weights-desktop.png")
        require("Weights do not add up to 100" in invalid_weight_result,
                f"Invalid total weight response was unexpected: {invalid_weight_result!r} at {page.url}")
        require("Your total grade is" not in invalid_weight_result,
                "Invalid weights incorrectly produced a grade")

        # The original category allowlist remains enforced for ordinary users.
        page.get_by_role("link", name="Calculate another result", exact=True).click()
        fill_calculator(
            page,
            ["Mathematics!", "Literature", "Physics", "N/A", "N/A"],
            [80, 100, 93, 0, 0],
            [25, 55, 20, 0, 0],
        )
        with page.expect_navigation(wait_until="networkidle", timeout=20000):
            page.locator("form.calculator").get_by_role("button", name="Calculate", exact=True).click()
        invalid_category_result = page.locator(".result-panel").inner_text()
        screenshot(page, "perfection-invalid-category-desktop.png")
        require("Malicious input blocked" in invalid_category_result,
                f"Category allowlist response was unexpected: {invalid_category_result!r} at {page.url}")

        require(not page_errors, "Uncaught browser errors: " + "; ".join(page_errors))
        print("PASS: desktop Home/About/calculator navigation, local CSS, five-row form, valid calculation, invalid weight and category validation")
    finally:
        browser.close()
