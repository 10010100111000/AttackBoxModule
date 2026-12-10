"use strict";

const assert = require("node:assert/strict");
const { chromium } = require("playwright");

const baseUrl = process.argv[2] || "http://horizontall.test";

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  const pageErrors = [];
  const failedRequests = [];
  const apiResponses = [];

  page.on("pageerror", (error) => pageErrors.push(error.message));
  page.on("requestfailed", (request) => {
    failedRequests.push({
      url: request.url(),
      error: request.failure() && request.failure().errorText,
    });
  });
  page.on("response", (response) => {
    if (response.url().includes("api-prod.horizontall.test/reviews")) {
      apiResponses.push({ url: response.url(), status: response.status() });
    }
  });

  try {
    const response = await page.goto(baseUrl, {
      waitUntil: "networkidle",
      timeout: 30000,
    });
    assert.equal(response.status(), 200, "public homepage must load");

    await page.locator(".review-card").nth(2).waitFor({
      state: "visible",
      timeout: 15000,
    });

    const cards = await page.locator(".review-card").evaluateAll((elements) =>
      elements.map((element) => ({
        name: element.querySelector(".review-author")?.textContent.trim(),
        quote: element.querySelector("blockquote")?.textContent.trim(),
        activeStars: element.querySelectorAll(".review-stars .is-active").length,
      }))
    );

    assert.deepEqual(cards, [
      { name: "wail", quote: "This is good service", activeStars: 4 },
      { name: "doe", quote: "i'm satisfied with the product", activeStars: 5 },
      {
        name: "john",
        quote: "create service with minimum price i hop i can buy more in the futur",
        activeStars: 5,
      },
    ], "the browser must render the exact three records returned by Strapi");

    assert.equal(await page.locator("#app[v-cloak]").count(), 0);
    assert.equal(await page.locator(".review-state").count(), 0);
    assert.ok(apiResponses.some((item) => item.status === 200));
    assert.deepEqual(pageErrors, []);
    assert.deepEqual(failedRequests, []);

    console.log(
      "PASS: Chromium loaded Horizontall, fetched Strapi reviews cross-origin, " +
      "and rendered all three records with the correct ratings."
    );
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
