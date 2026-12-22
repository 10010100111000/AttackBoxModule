const { chromium } = require("playwright");

const target = process.env.BROSCIENCE_TARGET || "broscience-target";
const base = "http://" + target;
const failures = [];

function check(condition, message) {
  if (!condition) throw new Error(message);
  console.log("[PASS] " + message);
}

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ ignoreHTTPSErrors: true, viewport: { width: 1440, height: 900 } });
  page.on("pageerror", error => failures.push(error.message));

  try {
    const home = await page.goto(base + "/", { waitUntil: "networkidle", timeout: 30000 });
    check(home && home.status() === 200, "Public home page loads in desktop Chromium");
    check(page.url().startsWith("https://"), "HTTP entry redirects to HTTPS without requiring a custom VHost");
    check((await page.title()).includes("BroScience"), "Home page title is correct");
    check(await page.locator(".exercise-card").count() >= 4, "The home page renders the seeded exercise cards");
    check(await page.locator(".exercise-card img").first().evaluate(img => img.complete && img.naturalWidth > 0),
          "Exercise image endpoint returns a browser-renderable image");

    await page.getByRole("link", { name: "Building a stronger foundation" }).first().click();
    await page.waitForLoadState("domcontentloaded");
    check(page.url().includes("/exercise.php?id=1"), "Exercise card navigation opens its detail page");
    check(await page.getByRole("heading", { name: "Building a stronger foundation" }).count() === 1,
          "Exercise detail displays the article title");
    check(await page.getByText("Comments", { exact: true }).count() === 1,
          "Exercise detail displays the comments section");
    check(await page.getByRole("link", { name: "Log in" }).count() >= 1,
          "Anonymous visitors are prompted to log in before commenting");

    await page.goto("https://" + target + "/register.php", { waitUntil: "domcontentloaded" });
    check(await page.locator('input[name="username"]').count() === 1 &&
          await page.locator('input[name="email"]').count() === 1 &&
          await page.locator('input[name="password-confirm"]').count() === 1,
          "Registration form exposes username, email and password confirmation");

    await page.goto("https://" + target + "/login.php", { waitUntil: "domcontentloaded" });
    check(await page.locator('input[name="username"]').count() === 1 &&
          await page.locator('input[name="password"]').count() === 1,
          "Login form exposes the expected account fields");

    await page.goto("https://" + target + "/user.php?id=2", { waitUntil: "domcontentloaded" });
    check((await page.locator("main").innerText()).includes("bill"),
          "Public member profile renders seeded account data");

    await page.goto("https://" + target + "/update_user.php", { waitUntil: "domcontentloaded" });
    check(page.url().includes("/login.php"), "Account settings require an authenticated session");

    await page.goto("https://" + target + "/includes/", { waitUntil: "domcontentloaded" });
    check((await page.locator("body").innerText()).includes("db_connect.php"),
          "The includes directory listing remains a reachable exploration path");

    check(failures.length === 0, "No uncaught JavaScript page errors occurred");
    console.log("PASS: BroScience desktop browser business smoke completed.");
  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exit(1);
});
