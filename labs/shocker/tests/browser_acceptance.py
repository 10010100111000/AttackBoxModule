from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
import os

BASE=os.environ.get("SHOCKER_BASE_URL","http://shocker-target").rstrip("/")
OUT=Path("artifacts"); OUT.mkdir(exist_ok=True)
CHECKS=[]; ERRORS=[]
def ok(value,label):
    assert value,label
    CHECKS.append(label); print("PASS:",label,flush=True)
def shot(page,name): page.screenshot(path=str(OUT/name),full_page=True)
def layout(page,label):
    d=page.evaluate("()=>({v:document.documentElement.clientWidth,d:document.documentElement.scrollWidth,b:document.body.scrollWidth})")
    ok(d["d"]<=d["v"]+4 and d["b"]<=d["v"]+4,label+" fits 1440px")

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    context=browser.new_context(viewport={"width":1440,"height":1000},device_scale_factor=1)
    page=context.new_page(); page.on("pageerror",lambda e:ERRORS.append(str(e)))
    print("[1/2] Apache default landing page",flush=True)
    response=page.goto(BASE+"/",wait_until="domcontentloaded",timeout=30000)
    ok(response is not None and response.status==200,"Shocker landing page returns HTTP 200")
    ok("Apache2 Debian Default Page" in page.title(),"Shocker preserves the real Apache default-page title")
    ok("It works!" in page.locator("h1").first.inner_text(),"Apache default-page heading is visible")
    ok("Debian systems" in page.locator("body").inner_text(),"Apache default-page explanatory content renders")
    layout(page,"Shocker landing page")
    images=page.locator("img").evaluate_all("(n)=>n.filter(x=>x.complete && x.naturalWidth===0).map(x=>x.src)")
    ok(not images,"Apache default-page images load")
    shot(page,"shocker-home-desktop.png")

    print("[2/2] Real CGI player-facing route",flush=True)
    response=page.goto(BASE+"/cgi-bin/user.sh",wait_until="domcontentloaded",timeout=30000)
    body=page.locator("body").inner_text()
    ok(response is not None and response.status==200,"Shocker CGI route returns HTTP 200")
    ok("uid=1000(shocker)" in body and "gid=1000(shocker)" in body,"CGI page displays the real service-account identity")
    ok("Content-Type" not in body,"CGI response does not leak its HTTP header into the page")
    shot(page,"shocker-cgi-desktop.png")
    ok(not ERRORS,"No uncaught browser JavaScript errors")
    report=["Shocker independent desktop Chromium review","Viewport: 1440x1000","Scope: original Apache Debian default page and the real CGI identity route; no exploit payloads executed","",*[ "PASS: "+x for x in CHECKS ],"Total checks: "+str(len(CHECKS)),"Result: PASS"]
    (OUT/"shocker-desktop-review-report.txt").write_text("\n".join(report)+"\n")
    print("SHOCKER DESKTOP REVIEW PASS",len(CHECKS),"checks",flush=True)
    context.close(); browser.close()
