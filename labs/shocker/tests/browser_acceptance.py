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
    print("[1/2] Shocker public landing page",flush=True)
    response=page.goto(BASE+"/",wait_until="domcontentloaded",timeout=30000)
    ok(response is not None and response.status==200,"Shocker landing page returns HTTP 200")
    ok(page.title()=="Shocker","Shocker document title is correct")
    ok("Don't Bug Me!" in page.locator("body").inner_text(),"Shocker original landing copy is visible")
    ok("user.sh" not in page.locator("body").inner_text(),"landing page does not reveal the unlinked CGI path")
    layout(page,"Shocker landing page")
    images=page.locator("img").evaluate_all("(n)=>n.filter(x=>x.complete && x.naturalWidth===0).map(x=>x.src)")
    ok(not images,"Shocker landing page has no broken images")
    shot(page,"shocker-home-desktop.png")

    print("[2/2] Real CGI player-facing route",flush=True)
    response=page.goto(BASE+"/cgi-bin/user.sh",wait_until="domcontentloaded",timeout=30000)
    body=page.locator("body").inner_text()
    ok(response is not None and response.status==200,"Shocker CGI route returns HTTP 200")
    ok("Just an uptime test script" in body and "load average" in body,"CGI page displays its real uptime output")
    ok("Content-Type" not in body,"CGI response does not leak its HTTP header into the page")
    shot(page,"shocker-cgi-desktop.png")
    ok(not ERRORS,"No uncaught browser JavaScript errors")
    report=["Shocker independent desktop Chromium review","Viewport: 1440x1000","Scope: custom Shocker landing page and normal native Apache CGI uptime route; no exploit payloads executed","",*[ "PASS: "+x for x in CHECKS ],"Total checks: "+str(len(CHECKS)),"Result: PASS"]
    (OUT/"shocker-desktop-review-report.txt").write_text("\n".join(report)+"\n")
    print("SHOCKER DESKTOP REVIEW PASS",len(CHECKS),"checks",flush=True)
    context.close(); browser.close()
