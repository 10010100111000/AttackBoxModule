from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
import os

BASE=os.environ.get("CODIFY_BASE_URL","http://codify-target").rstrip("/")
DIRECT=os.environ.get("CODIFY_DIRECT_URL","http://codify-target:3000").rstrip("/")
OUT=Path("artifacts"); OUT.mkdir(exist_ok=True)
CHECKS=[]; ERRORS=[]
PAGES={
 "/":"JavaScript Playground",
 "/about":"A playground for curious minds.",
 "/limitations":"Know the boundaries.",
 "/editor":"Try your code.",
 "/examples":"Start with a small idea.",
 "/support":"How can we help?"
}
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
def styles(page,label):
    hrefs=page.locator('link[rel~="stylesheet"][href]').evaluate_all("(n)=>n.map(x=>x.href)")
    local=[x for x in hrefs if urlparse(x).netloc==urlparse(page.url).netloc]
    ok(bool(local),label+" stylesheet reference")
    for href in local: ok(page.request.get(href).status==200,label+" stylesheet loads")
def links(page,label):
    hrefs=page.locator("a[href]").evaluate_all("(n)=>n.map(x=>x.getAttribute('href'))")
    ok(not any(x in ("#","javascript:void(0)") for x in hrefs),label+" no placeholder links")
    routes=sorted({urlparse(x).path or "/" for x in hrefs if x.startswith("/") and not x.startswith("//")})
    for route in routes:
        response=page.request.get(BASE+route)
        ok(response.status==200,label+" internal link "+route)

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    context=browser.new_context(viewport={"width":1440,"height":1000},device_scale_factor=1)
    page=context.new_page(); page.on("pageerror",lambda e:ERRORS.append(str(e)))
    print("[1/3] Public pages and navigation",flush=True)
    for route,marker in PAGES.items():
        go(page,BASE+route,"Codify "+route+" loads")
        ok(marker.lower() in page.locator("body").inner_text().lower(),"Codify "+route+" visible content")
        styles(page,"Codify "+route); links(page,"Codify "+route); layout(page,"Codify "+route)
        if route!="/editor": shot(page,"codify-"+("home" if route=="/" else route.strip("/"))+"-desktop.png")
        else: shot(page,"codify-editor-default-desktop.png")
    js=page.request.get(BASE+"/editor.js")
    ok(js.status==200 and "run-button" in js.text(),"Codify editor JavaScript loads")
    for route in PAGES:
        response=page.request.get(DIRECT+route)
        ok(response.status==200,"Direct Express route "+route+" returns HTTP 200")

    print("[2/3] Editor execution and visible states",flush=True)
    go(page,BASE+"/editor","Codify editor opens")
    code=page.locator("#code"); output=page.locator("#output"); status=page.locator("#run-status")
    ok(code.count()==1 and page.locator("#run-button").count()==1 and page.locator("#clear-button").count()==1,"Editor controls exist")
    code.fill('const os = require("os"); console.log("Hello from Codify"); console.log("Platform:", os.platform()); 6 * 7;')
    page.get_by_role("button",name="Run code",exact=True).click()
    page.wait_for_function("document.querySelector('#run-status').textContent === 'Finished'",timeout=15000)
    text=output.inner_text()
    ok("Hello from Codify" in text and "Platform: linux" in text and "=> 42" in text,"Editor displays console output, allowed module and return value")
    shot(page,"codify-editor-success-desktop.png")
    page.get_by_role("button",name="Clear",exact=True).click()
    ok(output.inner_text()=="" and status.inner_text()=="Ready to run","Editor Clear resets output and status")

    code.fill("require('fs');")
    page.get_by_role("button",name="Run code",exact=True).click()
    page.wait_for_function("document.querySelector('#run-status').textContent === 'Program returned an error'",timeout=10000)
    ok("fs" in output.inner_text() and "not allowed" in output.inner_text(),"Editor shows restricted-module error")
    shot(page,"codify-editor-restricted-module-desktop.png")

    code.fill("")
    page.get_by_role("button",name="Run code",exact=True).click()
    page.wait_for_function("document.querySelector('#run-status').textContent === 'Program returned an error'",timeout=10000)
    ok("Please enter JavaScript code" in output.inner_text(),"Editor shows empty-input validation")

    code.fill("x" * 24001)
    page.get_by_role("button",name="Run code",exact=True).click()
    page.wait_for_function("document.querySelector('#run-status').textContent === 'Program returned an error'",timeout=10000)
    ok("too large" in output.inner_text().lower(),"Editor shows oversized-input validation")

    code.fill("while (true) {}")
    page.get_by_role("button",name="Run code",exact=True).click()
    page.wait_for_function("document.querySelector('#run-status').textContent === 'Program returned an error'",timeout=15000)
    ok("timed out" in output.inner_text().lower(),"Editor shows vm2 execution timeout")
    shot(page,"codify-editor-error-states-desktop.png")

    print("[3/3] Final browser diagnostics",flush=True)
    ok(not ERRORS,"No uncaught browser JavaScript errors")
    report=["Codify independent desktop Chromium review","Viewport: 1440x1000","Scope: all six pages, navigation, links, local CSS/JS, direct Express routes, editor success/error/clear states","",*[ "PASS: "+x for x in CHECKS ],"Total checks: "+str(len(CHECKS)),"Result: PASS"]
    (OUT/"codify-desktop-review-report.txt").write_text("\n".join(report)+"\n")
    print("CODIFY DESKTOP REVIEW PASS",len(CHECKS),"checks",flush=True)
    context.close(); browser.close()
