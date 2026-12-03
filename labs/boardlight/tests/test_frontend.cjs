const fs = require("node:fs");
const path = require("node:path");
const { chromium } = require("/tmp/boardlight-e2e/node_modules/playwright");
const AxeBuilder = require("/tmp/boardlight-e2e/node_modules/@axe-core/playwright").default;

const base = process.env.BOARDLIGHT_BASE || "http://boardlight.trytopwn.test:18080";
const output = "artifacts/boardlight-frontend";
fs.mkdirSync(output, { recursive: true });

const routes = [
  { path: "/index.php", name: "home", title: "Cybersecurity Solutions", h1: "Defending what" },
  { path: "/about.php", name: "about", title: "About", h1: "Focused on the long game." },
  { path: "/do.php", name: "services", title: "Services", h1: "Security that keeps up." },
  { path: "/contact.php", name: "contact", title: "Contact", h1: "Let's talk security." },
];
const viewports = [
  { name: "desktop-1440", width: 1440, height: 1000 },
  { name: "laptop-1024", width: 1024, height: 768 },
  { name: "tablet-900", width: 900, height: 900 },
  { name: "tablet-820", width: 820, height: 900 },
  { name: "tablet-801", width: 801, height: 900 },
  { name: "tablet-768", width: 768, height: 1024 },
  { name: "mobile-390", width: 390, height: 844 },
  { name: "mobile-320", width: 320, height: 720 },
];
const failures = [];
const consoleErrors = [];
const failedRequests = [];
const check = (condition, message) => { if (!condition) failures.push(message); };

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  page.on("console", msg => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  page.on("pageerror", error => consoleErrors.push(error.message));
  page.on("requestfailed", request => {
    if (request.url().startsWith(base)) failedRequests.push(request.url() + " :: " + request.failure()?.errorText);
  });

  for (const viewport of viewports) {
    await page.setViewportSize({ width: viewport.width, height: viewport.height });
    for (const route of routes) {
      const response = await page.goto(base + route.path, { waitUntil: "networkidle" });
      check(response && response.status() === 200, viewport.name + " " + route.path + " did not return HTTP 200");
      await page.evaluate(() => document.fonts.ready);
      check(await page.title().then(t => t.includes("BoardLight")), viewport.name + " " + route.name + " title missing");
      check(await page.locator("main h1").count() === 1, viewport.name + " " + route.name + " must have one main H1");
      check(await page.locator("main h1").innerText().then(t => t.includes(route.h1)), viewport.name + " " + route.name + " H1 content mismatch");
      check(await page.locator("header nav a").count() === 4, viewport.name + " " + route.name + " navigation links missing");
      check(await page.locator("header nav a.active").count() === 1, viewport.name + " " + route.name + " active navigation state missing");

      const geometry = await page.evaluate(() => {
        const rect = selector => {
          const el = document.querySelector(selector);
          if (!el) return null;
          const r = el.getBoundingClientRect();
          return { x:r.x, y:r.y, right:r.right, bottom:r.bottom, width:r.width, height:r.height };
        };
        const doc = document.documentElement;
        const body = document.body;
        return {
          viewport: innerWidth,
          documentWidth: doc.scrollWidth,
          bodyWidth: body.scrollWidth,
          frame: rect("main .frame"),
          brand: rect(".brand"),
          nav: rect("header nav"),
          heroCopy: rect(".hero-grid > div:first-child"),
          orbit: rect(".orbit-two"),
          cards: [...document.querySelectorAll(".cards .card")].map(el => {
            const r = el.getBoundingClientRect();
            return { x:r.x, right:r.right, width:r.width };
          }),
          contactGrid: rect(".contact-grid"),
          formPanel: rect(".form-panel"),
        };
      });
      check(geometry.documentWidth <= viewport.width, viewport.name + " " + route.name + " document horizontal overflow: " + geometry.documentWidth + " > " + viewport.width);
      check(geometry.bodyWidth <= viewport.width, viewport.name + " " + route.name + " body horizontal overflow");
      check(geometry.frame && geometry.frame.x >= -1 && geometry.frame.right <= viewport.width + 1, viewport.name + " " + route.name + " content frame outside viewport");
      if (geometry.brand && geometry.nav) {
        const overlap = Math.min(geometry.brand.right, geometry.nav.right) - Math.max(geometry.brand.x, geometry.nav.x);
        check(overlap <= 1 || geometry.nav.y >= geometry.brand.bottom - 1, viewport.name + " " + route.name + " brand and nav overlap");
      }
      if (route.name === "home" && geometry.heroCopy && geometry.orbit) {
        const xOverlap = Math.min(geometry.heroCopy.right, geometry.orbit.right) - Math.max(geometry.heroCopy.x, geometry.orbit.x);
        const yOverlap = Math.min(geometry.heroCopy.bottom, geometry.orbit.bottom) - Math.max(geometry.heroCopy.y, geometry.orbit.y);
        check(!(xOverlap > 1 && yOverlap > 1), viewport.name + " hero illustration overlaps hero copy");
      }
      for (let index = 1; index < geometry.cards.length; index++) {
        check(geometry.cards[index].x >= geometry.cards[index - 1].right - 1, viewport.name + " " + route.name + " cards overlap");
      }

      if (viewport.name === "desktop-1440" || viewport.name === "mobile-390") {
        await page.screenshot({
          path: path.join(output, viewport.name + "-" + route.name + ".png"),
          fullPage: true,
          animations: "disabled",
        });
        const axe = await new AxeBuilder({ page })
          .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
          .analyze();
        for (const violation of axe.violations) {
          failures.push(viewport.name + " " + route.name + " axe " + violation.id + ": " + violation.nodes.map(n => n.target.join(",")).join("; "));
        }
      }
      console.log("PASS layout " + viewport.name + " " + route.path);
    }
  }

  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(base + "/index.php", { waitUntil: "networkidle" });
  await page.getByRole("link", { name: "Explore our services" }).click();
  check(new URL(page.url()).pathname === "/do.php", "Home CTA did not navigate to Services");
  await page.getByRole("link", { name: "Contact BoardLight" }).click().catch(async () => {
    await page.getByRole("link", { name: "Contact" }).click();
  });
  check(new URL(page.url()).pathname === "/contact.php", "Contact navigation did not open contact page");
  await page.getByLabel("Full name").fill("Frontend Browser Test");
  await page.getByLabel("Email address").fill("frontend-browser@example.test");
  await page.getByLabel("How can we help?").fill("Please contact me about a security assessment.");
  await page.getByRole("button", { name: "Send inquiry" }).click();
  await page.getByRole("status").waitFor();
  check((await page.getByRole("status").innerText()).includes("saved for review"), "Contact form did not show success feedback");
  console.log("PASS browser navigation and contact form interaction");

  check(consoleErrors.length === 0, "Browser console errors: " + consoleErrors.join(" | "));
  check(failedRequests.length === 0, "Browser request failures: " + failedRequests.join(" | "));
  await browser.close();

  if (failures.length) {
    console.error("FRONTEND CHECK FAILED");
    for (const failure of failures) console.error(" - " + failure);
    process.exit(1);
  }
  console.log("PASS: all four pages, eight viewports, browser interactions, console/network checks, and WCAG 2.1 AA axe scans");
})().catch(async error => {
  console.error(error.stack || error);
  process.exit(1);
});
