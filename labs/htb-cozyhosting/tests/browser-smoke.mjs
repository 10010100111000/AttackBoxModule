import assert from "node:assert/strict";
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const here = path.dirname(fileURLToPath(import.meta.url));
const artifacts = path.join(here, "artifacts");
const baseURL = process.env.COZY_BASE_URL || "http://127.0.0.1:18080";

await fs.mkdir(artifacts, { recursive: true });

const browser = await chromium.launch({ headless: true });
const failures = [];
const checkAsset = (response) => {
  if (response.url().includes("/webjars/") && response.status() >= 400) {
    failures.push("asset " + response.status() + ": " + response.url());
  }
};

try {
  const desktop = await browser.newPage({
    viewport: { width: 1440, height: 1000 },
    deviceScaleFactor: 1,
  });
  desktop.on("pageerror", (error) => failures.push("desktop page error: " + error.message));
  desktop.on("response", checkAsset);

  const homeResponse = await desktop.goto(baseURL, { waitUntil: "networkidle" });
  assert.equal(homeResponse.status(), 200, "landing page must return HTTP 200");
  assert.match(await desktop.locator("main h1").first().innerText(), /Hosting that feels/);
  assert.equal(await desktop.locator("#services").count(), 1);
  assert.equal(await desktop.locator("#why-cozy").count(), 1);
  assert.equal(await desktop.locator("#plans").count(), 1);
  assert.equal(await desktop.locator('link[href*="bootstrap.min.css"]').count(), 1);
  assert.equal(await desktop.locator('link[href*="bootstrap-icons.min.css"]').count(), 1);
  await desktop.screenshot({
    path: path.join(artifacts, "landing-desktop.png"),
    fullPage: true,
  });

  await desktop.locator('a[href="/login"]').first().click();
  await desktop.waitForURL("**/login");
  assert.equal(await desktop.locator("#username").isVisible(), true);
  assert.equal(await desktop.locator("#password").isVisible(), true);
  assert.equal(
    (await desktop.locator('button[type="submit"]').innerText()).includes("Sign in"),
    true,
  );
  await desktop.screenshot({
    path: path.join(artifacts, "login-desktop.png"),
    fullPage: true,
  });

  const mobile = await browser.newPage({
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 1,
    isMobile: true,
    hasTouch: true,
  });
  mobile.on("pageerror", (error) => failures.push("mobile page error: " + error.message));
  mobile.on("response", checkAsset);

  const mobileResponse = await mobile.goto(baseURL, { waitUntil: "networkidle" });
  assert.equal(mobileResponse.status(), 200, "mobile landing page must return HTTP 200");
  const horizontalOverflow = await mobile.evaluate(
    () => document.documentElement.scrollWidth > window.innerWidth,
  );
  assert.equal(horizontalOverflow, false, "mobile landing page must not overflow horizontally");
  await mobile.screenshot({
    path: path.join(artifacts, "landing-mobile.png"),
    fullPage: true,
  });

  await mobile.getByRole("button", { name: "Toggle navigation" }).click();
  await mobile.locator("#mainNav.show").waitFor({ state: "visible", timeout: 5000 });
  assert.equal(
    await mobile.locator("#mainNav").evaluate((element) => element.classList.contains("show")),
    true,
    "mobile navigation must expand when toggled",
  );
  await mobile.screenshot({
    path: path.join(artifacts, "landing-mobile-nav.png"),
    fullPage: true,
  });

  await mobile.locator('a[href="/login"]').first().click();
  await mobile.waitForURL("**/login");
  assert.equal(await mobile.locator("#username").isVisible(), true);
  assert.equal(await mobile.locator("#password").isVisible(), true);
  const loginOverflow = await mobile.evaluate(
    () => document.documentElement.scrollWidth > window.innerWidth,
  );
  assert.equal(loginOverflow, false, "mobile login page must not overflow horizontally");
  await mobile.screenshot({
    path: path.join(artifacts, "login-mobile.png"),
    fullPage: true,
  });

  assert.deepEqual(failures, [], "browser must not report page errors or failed WebJar assets");
  console.log("PASS: desktop/mobile landing, navigation, login form, local assets and screenshots.");
} finally {
  await browser.close();
}
