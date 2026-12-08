from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
import os

BASE=os.environ.get("PREVIOUS_BASE_URL","http://previous.test").rstrip("/")
OUT=Path("artifacts"); OUT.mkdir(exist_ok=True)
CHECKS=[]; ERRORS=[]
def ok(value,label):
    assert value,label
    CHECKS.append(label); print("PASS:",label,flush=True)
def go(page,url,label):
    response=page.goto(url,wait_until="domcontentloaded",timeout=30000)
    ok(response is not None and response.status==200,label)
def shot(page,name): page.screenshot(path=str(OUT/name),full_page=True)
def layout(page,label):
    d=page.evaluate("()=>({v:document.documentElement.clientWidth,d:document.documentElement.scrollWidth,b:document.body.scrollWidth})")
    ok(d["d"]<=d["v"]+4 and d["b"]<=d["v"]+4,label+" fits 1440px")
def assets(page,label):
    hrefs=page.locator('link[rel~="stylesheet"][href]').evaluate_all("(n)=>n.map(x=>x.href)")
    local=[x for x in hrefs if urlparse(x).netloc==urlparse(page.url).netloc]
    ok(bool(local),label+" local CSS references")
    for href in local: ok(page.request.get(href).status==200,label+" CSS loads")
def links(page,label):
    hrefs=page.locator("a[href]").evaluate_all("(n)=>n.map(x=>x.getAttribute('href'))")
    ok(not any(x in ("#","javascript:void(0)") for x in hrefs),label+" no placeholder links")
    routes=sorted({urlparse(x).path or "/" for x in hrefs if x.startswith("/") and not x.startswith("//")})
    ok(bool(routes),label+" exposes internal navigation routes")
    ok(all(route.startswith("/") for route in routes),label+" internal links use local paths")

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    guest=browser.new_context(viewport={"width":1440,"height":1000})
    page=guest.new_page(); page.on("pageerror",lambda e:ERRORS.append(str(e)))
    print("[1/3] Public PreviousJS and authentication gate",flush=True)
    go(page,BASE+"/","PreviousJS landing page")
    ok("PreviousJS - The framework for what comes next" in page.title(),"PreviousJS page title")
    ok("Build what comes next." in page.locator("h1").inner_text(),"PreviousJS hero heading")
    assets(page,"PreviousJS landing"); layout(page,"PreviousJS landing"); links(page,"PreviousJS landing")
    shot(page,"previous-home-desktop.png")
    page.goto(BASE+"/docs",wait_until="domcontentloaded")
    ok("/signin" in page.url,"Unauthenticated Docs redirects to sign-in")
    ok(urlparse(page.url).netloc==urlparse(BASE).netloc,"Docs redirect preserves the public hostname")
    ok(page.locator("#username").is_visible() and page.locator("#password").is_visible(),"Sign-in form is visible")
    assets(page,"Sign-in"); layout(page,"Sign-in")
    shot(page,"previous-signin-desktop.png")
    page.locator("#username").fill("invalid-user")
    page.locator("#password").fill("invalid-password")
    page.get_by_role("button",name="Continue").click()
    ok(page.get_by_role("alert").is_visible(),"Invalid credentials show an accessible error")
    page.locator("#username").fill("jeremy")
    page.locator("#password").fill("MyNameIsJeremyAndILovePancakes")
    page.get_by_role("button",name="Continue").click()
    page.wait_for_url("**/docs",timeout=20000)
    ok("Build with confidence." in page.locator("h1").inner_text(),"Valid NextAuth login opens Docs")
    layout(page,"Docs overview"); links(page,"Docs overview")
    ok(page.locator(".docs-card").nth(1).locator(".card-icon").inner_text().strip()=="{}","Examples card displays its code icon")
    shot(page,"previous-docs-overview-desktop.png")

    print("[2/3] Documentation navigation and example download",flush=True)
    for route,heading,name in [
        ("/docs/content/getting-started","Getting started","getting-started"),
        ("/docs/components/layout","Layout component","layout"),
        ("/docs/components/sidebar","Sidebar component","sidebar")
    ]:
        go(page,BASE+route,"Docs route "+route)
        ok(heading in page.locator("h1").inner_text(),"Docs heading "+heading)
        layout(page,"Docs "+name); links(page,"Docs "+name)
        shot(page,"previous-docs-"+name+"-desktop.png")
    go(page,BASE+"/docs/content/examples","Protected Examples page")
    ok("Current release fingerprint" in page.locator("body").inner_text(),"Examples page renders release fingerprint")
    ok("Download example" in page.locator("body").inner_text(),"Examples page exposes normal download action")
    # This page contains the Web Flag; deliberately do not screenshot it.
    link=page.locator('a[href="/api/download?example=hello-world.ts"]')
    ok(link.count()==1,"Examples page has the real starter download link")
    with page.expect_download(timeout=30000) as info:
        link.click()
    download=info.value
    ok(download.suggested_filename=="hello-world.ts","Starter download uses the expected filename")
    path=download.path()
    data=Path(path).read_text(encoding="utf-8")
    ok('import { App } from "previous";' in data and "const app = new App();" in data and "app.start();" in data,
       "Downloaded TypeScript starter matches the on-page example")

    print("[3/3] Unauthenticated download gate and diagnostics",flush=True)
    anonymous_context=browser.new_context(viewport={"width":1440,"height":1000})
    guest_page=anonymous_context.new_page()
    guest_page.goto(BASE+"/api/download?example=hello-world.ts",wait_until="domcontentloaded")
    ok("/signin" in guest_page.url,"Unauthenticated example download redirects to sign-in")
    ok(urlparse(guest_page.url).netloc==urlparse(BASE).netloc,"Download redirect preserves the public hostname")
    anonymous_context.close()
    ok(not ERRORS,"No uncaught browser JavaScript errors")
    report=["Previous independent desktop Chromium review","Viewport: 1440x1000","Scope: public landing, sign-in errors/success, protected Docs routes, sidebar navigation, normal example download and anonymous gates","Examples page contains the Web Flag and is intentionally excluded from screenshots.",*[ "PASS: "+x for x in CHECKS ],"Total checks: "+str(len(CHECKS)),"Result: PASS"]
    (OUT/"previous-desktop-review-report.txt").write_text("\n".join(report)+"\n")
    print("PREVIOUS DESKTOP REVIEW PASS",len(CHECKS),"checks",flush=True)
    guest.close(); browser.close()
