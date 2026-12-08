from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
import os

BASE=os.environ.get("DOWN_BASE_URL","http://down-target").rstrip("/")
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
def css(page):
    hrefs=page.locator('link[rel~="stylesheet"][href]').evaluate_all("(n)=>n.map(x=>x.href)")
    local=[x for x in hrefs if urlparse(x).netloc==urlparse(page.url).netloc]
    ok(bool(local),"Down local stylesheet reference")
    for href in local:
        response=page.request.get(href)
        ok(response.status==200 and "text/css" in response.headers.get("content-type","") and len(response.body())>500,"Down stylesheet loads")

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    context=browser.new_context(viewport={"width":1440,"height":1000},device_scale_factor=1)
    page=context.new_page(); page.on("pageerror",lambda e:ERRORS.append(str(e)))
    print("[1/2] Public URL checker",flush=True)
    go(page,BASE+"/index.php","Down homepage loads")
    ok(page.title()=="Is it down or just me?","Down document title")
    ok("Is that website down, or is it just you?" in page.locator("h1").inner_text(),"Down public heading")
    css(page); layout(page,"Down public page")
    form=page.locator('form[action="/index.php"][method="post"]')
    url=form.locator('input[name="url"]')
    ok(form.count()==1 and url.get_attribute("type")=="url" and url.get_attribute("required") is not None,"Down public URL form is wired")
    shot(page,"down-public-home-desktop.png")
    url.fill("http://127.0.0.1/")
    form.locator('button[type="submit"]').click()
    ok(page.locator(".result").is_visible() and "It is up. It's just you!" in page.locator(".result").inner_text(),"Down normal URL check returns visible success")
    shot(page,"down-public-result-desktop.png")
    form=page.locator('form[action="/index.php"][method="post"]')
    form.locator('input[name="url"]').fill("ftp://example.test")
    form.locator('button[type="submit"]').click()
    ok("Only protocols http or https allowed." in page.locator(".result").inner_text(),"Down rejects unsupported URL protocol")

    print("[2/2] Hidden expert TCP mode",flush=True)
    go(page,BASE+"/index.php?expertmode=tcp","Down expert TCP route loads")
    ok("Is the port refused, or is it just you?" in page.locator("h1").inner_text(),"Down expert heading")
    form=page.locator('form[action="/index.php?expertmode=tcp"][method="post"]')
    ip=form.locator('input[name="ip"]'); port=form.locator('input[name="port"]')
    ok(form.count()==1 and ip.get_attribute("type")=="text" and port.get_attribute("type")=="number","Down expert IP and numeric port fields")
    ok(ip.get_attribute("required") is not None and port.get_attribute("required") is not None,"Down expert fields are required")
    layout(page,"Down expert page"); shot(page,"down-expert-home-desktop.png")
    ip.fill("127.0.0.1"); port.fill("80")
    form.locator('button[type="submit"]').click()
    ok(page.locator(".result").is_visible() and "Port reachable." in page.locator(".result").inner_text(),"Down expert mode returns real TCP check result")
    shot(page,"down-expert-result-desktop.png")
    form=page.locator('form[action="/index.php?expertmode=tcp"][method="post"]')
    form.locator('input[name="ip"]').fill("not-an-ip"); form.locator('input[name="port"]').fill("80")
    form.locator('button[type="submit"]').click()
    ok("Please enter a valid IP and port." in page.locator(".result").inner_text(),"Down expert mode displays invalid-IP feedback")
    ok(not ERRORS,"Down has no uncaught browser JavaScript errors")
    report=["Down independent desktop Chromium review","Viewport: 1440x1000","Scope: public URL checker, valid/invalid URL results, hidden expert TCP mode, numeric port field and real local TCP check","",*[ "PASS: "+x for x in CHECKS ],"Total checks: "+str(len(CHECKS)),"Result: PASS"]
    (OUT/"down-desktop-review-report.txt").write_text("\n".join(report)+"\n")
    print("DOWN DESKTOP REVIEW PASS",len(CHECKS),"checks",flush=True)
    context.close(); browser.close()
