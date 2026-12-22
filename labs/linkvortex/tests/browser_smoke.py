#!/usr/bin/env python3
from playwright.sync_api import sync_playwright, expect

BASE = "http://127.0.0.1:18080"


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        response = page.goto(BASE + "/", wait_until="networkidle", timeout=45000)
        assert response and response.status == 200
        expect(page.locator("body")).to_contain_text("BitByBit Hardware")
        expect(page.locator("article")).to_have_count(4)
        page.screenshot(path="/tmp/linkvortex-home.png", full_page=True)

        page.goto(BASE + "/about-bitbybit-hardware/", wait_until="networkidle", timeout=30000)
        expect(page.locator("body")).to_contain_text("About BitByBit Hardware")

        page.goto(BASE + "/ghost/", wait_until="networkidle", timeout=30000)
        expect(page.locator('input[name="identification"]')).to_be_visible()
        page.locator('input[name="identification"]').fill("admin@linkvortex.ttp")
        page.locator('input[name="password"]').fill("OctopiFociPilfer45")
        page.locator('button[type="submit"]').click()
        expect(page.locator("body")).to_contain_text("Posts", timeout=30000)
        assert not errors, "Browser runtime errors: " + repr(errors)
        print("PASS: public Ghost pages and real Admin login render in Chromium")
        browser.close()


if __name__ == "__main__":
    main()
