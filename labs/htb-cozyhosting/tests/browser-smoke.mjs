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
  if ((response.url().includes("/webjars/") || response.url().includes("/assets/") || response.url().includes("/js/")) && response.status() >= 400) {
    failures.push("asset " + response.status() + ": " + response.url());
  }
};

try {
  const desktop = await browser.newPage({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 1 });
  desktop.on("pageerror", (error) => failures.push("desktop page error: " + error.message));
  desktop.on("response", checkAsset);

  const homeResponse = await desktop.goto(baseURL, { waitUntil: "networkidle" });
  assert.equal(homeResponse.status(), 200, "landing page must return HTTP 200");
  assert.match(await desktop.locator("main h1").first().innerText(), /modern solutions for growing your business/i);
  assert.equal(await desktop.locator("#services").count(), 1);
  assert.equal(await desktop.locator("#pricing").count(), 1);
  assert.ok(await desktop.locator("#header .brand-logo").evaluate((element) => element.complete && element.naturalWidth > 0), "original Cozy Hosting logo must load");
  assert.ok(await desktop.locator(".hero-image").evaluate((element) => element.complete && element.naturalWidth > 0), "original hero illustration must load");
  assert.equal(await desktop.locator(".service-image").count(), 3);
  assert.equal(await desktop.locator(".plan-image").count(), 4);
  for (const image of await desktop.locator(".service-image, .plan-image").all()) {
    assert.ok(await image.evaluate((element) => element.complete && element.naturalWidth > 0), "original service and pricing illustrations must load");
  }
  assert.equal(await desktop.locator('.site-header a[href="/login"]').count(), 1);
  for (const plan of ["Free Plan", "Starter Plan", "Business Plan", "Ultimate Plan"]) {
    const card = desktop.locator(".price-card").filter({ hasText: plan });
    assert.equal(await card.count(), 1, plan + " must be present exactly once");
  }
  for (const [plan, price] of [["Free Plan", "$0"], ["Starter Plan", "$19"], ["Business Plan", "$29"], ["Ultimate Plan", "$49"]]) {
    assert.ok((await desktop.locator(".price-card").filter({ hasText: plan }).innerText()).includes(price), plan + " price is missing");
  }
  assert.equal(await desktop.locator(".plan-ribbon").count(), 1, "featured plan ribbon must be present");
  assert.equal(await desktop.locator(".plan-ribbon").evaluate((element) => getComputedStyle(element).position), "absolute");
  for (const heading of ["Useful Links", "Our Services", "Contact Us"]) {
    assert.equal(await desktop.getByRole("heading", { name: heading }).count(), 1, heading + " footer section is missing");
  }
  assert.equal(await desktop.locator('link[href*="bootstrap.min.css"]').count(), 1);
  assert.equal(await desktop.locator('link[href*="bootstrap-icons.min.css"]').count(), 1);
  await desktop.screenshot({ path: path.join(artifacts, "landing-desktop.png"), fullPage: true });
  await desktop.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
  await desktop.locator(".back-to-top.active").waitFor({ state: "visible", timeout: 5000 });
  await desktop.locator(".back-to-top").click();
  await desktop.waitForFunction(() => window.scrollY < 20, null, { timeout: 5000 });

  await desktop.locator('.site-header a[href="/login"]').click();
  await desktop.waitForURL("**/login");
  assert.equal(await desktop.locator("#username").isVisible(), true);
  assert.equal(await desktop.locator("#password").isVisible(), true);
  assert.equal(await desktop.locator("#rememberMe").isVisible(), true);
  assert.equal(await desktop.locator('button[type="submit"]').innerText(), "Login");
  await desktop.screenshot({ path: path.join(artifacts, "login-desktop.png"), fullPage: true });

  const sessionResponse = await desktop.request.get(baseURL + "/actuator/sessions");
  assert.equal(sessionResponse.status(), 200, "Sessions Actuator must return HTTP 200");
  const sessions = await sessionResponse.json();
  const sessionId = Object.keys(sessions).find((id) => sessions[id] === "kanderson");
  assert.ok(sessionId, "seeded K. Anderson session must be discoverable");

  const adminContext = await browser.newContext({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 1 });
  await adminContext.addCookies([{ name: "JSESSIONID", value: sessionId, url: baseURL, httpOnly: true }]);
  const admin = await adminContext.newPage();
  admin.on("pageerror", (error) => failures.push("admin page error: " + error.message));
  admin.on("response", checkAsset);
  const adminResponse = await admin.goto(baseURL + "/admin", { waitUntil: "networkidle" });
  assert.equal(adminResponse.status(), 200, "stolen session must open the Cozy Cloud dashboard");
  assert.equal(await admin.locator(".admin-brand").innerText(), "Cozy Cloud");
  assert.ok(await admin.locator(".admin-logo").evaluate((element) => element.complete && element.naturalWidth > 0), "original dashboard logo must load");
  assert.ok(await admin.locator(".account-avatar-image").evaluate((element) => element.complete && element.naturalWidth > 0), "original profile image must load");
  assert.equal(await admin.getByText("K. Anderson").count(), 1);
  assert.equal(await admin.getByText("Recent Sales").count(), 1);
  assert.equal(await admin.getByText("Running software").count(), 1);
  assert.equal(await admin.locator("#trafficChart").count(), 1);
  assert.ok(await admin.locator("#trafficChart canvas").count() >= 1, "ECharts pie chart must render a canvas");
  assert.equal(await admin.getByText("Include host into automatic patching").count(), 1);
  assert.equal(await admin.locator(".admin-footer").count(), 1, "original dashboard footer must be present");
  await admin.screenshot({ path: path.join(artifacts, "admin-desktop.png"), fullPage: true });
  await admin.setViewportSize({ width: 1440, height: 500 });
  await admin.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
  await admin.locator(".back-to-top.active").waitFor({ state: "visible", timeout: 5000 });
  await admin.locator(".back-to-top").click();
  await admin.waitForFunction(() => window.scrollY < 20, null, { timeout: 5000 });
  await admin.locator(".notification").click();
  await admin.locator(".notifications.show").waitFor({ state: "visible", timeout: 5000 });
  assert.equal(await admin.getByText("Keep your hosts patched!").count(), 1);
  assert.match(await admin.locator("#maintenance-reference").innerText(), /TTP\{/);
  assert.equal(await admin.locator("#host").inputValue(), "");
  assert.equal(await admin.locator("#username").inputValue(), "");
  assert.equal(await admin.locator("#host").getAttribute("placeholder"), "example.com");
  assert.equal(await admin.locator("#username").getAttribute("placeholder"), "user");
  assert.equal(await admin.locator('form[action="/executessh"]').count(), 1);
  await admin.screenshot({ path: path.join(artifacts, "admin-notifications.png"), fullPage: true });
  await adminContext.close();

  const mobile = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  mobile.on("pageerror", (error) => failures.push("mobile page error: " + error.message));
  mobile.on("response", checkAsset);
  const mobileResponse = await mobile.goto(baseURL, { waitUntil: "networkidle" });
  assert.equal(mobileResponse.status(), 200, "mobile landing page must return HTTP 200");
  assert.equal(await mobile.evaluate(() => document.documentElement.scrollWidth > window.innerWidth), false, "mobile landing page must not overflow horizontally");
  await mobile.screenshot({ path: path.join(artifacts, "landing-mobile.png"), fullPage: true });
  await mobile.getByRole("button", { name: "Toggle navigation" }).click();
  await mobile.locator("#mainNav.show").waitFor({ state: "visible", timeout: 5000 });
  assert.equal(await mobile.locator("#mainNav").evaluate((element) => element.classList.contains("show")), true);
  await mobile.screenshot({ path: path.join(artifacts, "landing-mobile-nav.png"), fullPage: true });
  await mobile.locator('.site-header a[href="/login"]').click();
  await mobile.waitForURL("**/login");
  assert.equal(await mobile.locator("#username").isVisible(), true);
  assert.equal(await mobile.locator("#password").isVisible(), true);
  assert.equal(await mobile.locator("#rememberMe").getAttribute("name"), "remember");
  assert.equal(await mobile.evaluate(() => document.documentElement.scrollWidth > window.innerWidth), false, "mobile login page must not overflow horizontally");
  await mobile.screenshot({ path: path.join(artifacts, "login-mobile.png"), fullPage: true });

  // Verify GET logout on a separate anonymous session. Keep the mobile
  // session alive so the following Actuator check still sees UNAUTHORIZED.
  const logoutContext = await browser.newContext();
  const logoutPage = await logoutContext.newPage();
  const logoutLogin = await logoutPage.goto(baseURL + "/login", { waitUntil: "networkidle" });
  assert.equal(logoutLogin.status(), 200, "logout test session must be created from the login page");
  const logoutResponse = await logoutContext.request.get(baseURL + "/logout", { maxRedirects: 0 });
  assert.equal(logoutResponse.status(), 204, "GET /logout must return the original 204 response");
  const afterLogout = await logoutContext.request.get(baseURL + "/admin");
  assert.equal(afterLogout.status(), 401, "GET /logout must invalidate its own session");
  await logoutContext.close();

  assert.deepEqual(failures, [], "browser must not report page errors or failed WebJar assets");
  console.log("PASS: FlexStart-style desktop/mobile landing, centered login, Cozy Cloud dashboard and maintenance form.");
} finally {
  await browser.close();
}
