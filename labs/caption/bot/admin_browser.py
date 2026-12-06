import asyncio
import logging
import os

from playwright.async_api import async_playwright

BASE_URL = os.environ.get("CAPTION_BASE_URL", "http://caption.ttp")
ADMIN_USERNAME = os.environ.get("CAPTION_ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ["CAPTION_ADMIN_PASSWORD"]
INTERVAL = float(os.environ.get("CAPTION_MONITOR_INTERVAL", "12"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("caption-admin-browser")


async def main():
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"],
        )
        context = await browser.new_context()
        page = await context.new_page()
        await page.goto(BASE_URL + "/login", wait_until="domcontentloaded", timeout=20000)
        await page.locator('input[name="username"]').fill(ADMIN_USERNAME)
        await page.locator('input[name="password"]').fill(ADMIN_PASSWORD)
        await page.locator('button[type="submit"]').click()
        await page.wait_for_url("**/home", timeout=15000)
        log.info("administrator review browser authenticated")
        # The monitor must revalidate the shared inventory on every review.
        # Otherwise Chromium's local max-age cache can hide a newly poisoned
        # shared Varnish response from this long-lived browser context.
        await page.set_extra_http_headers({"Cache-Control": "no-cache"})

        while True:
            try:
                response = await page.goto(
                    BASE_URL + "/firewalls",
                    wait_until="domcontentloaded",
                    timeout=20000,
                )
                log.info(
                    "reviewed firewall inventory: status=%s cache=%s",
                    response.status if response else "none",
                    response.headers.get("x-cache", "none") if response else "none",
                )
            except Exception as exc:
                log.warning("admin browser review request failed: %s", exc)
            await asyncio.sleep(INTERVAL)


if __name__ == "__main__":
    asyncio.run(main())
