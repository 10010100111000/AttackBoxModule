from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from business import login, verify_identity_edit_roundtrip, read_message
import os

BASE=os.environ.get("OUTBOUND_BASE_URL","http://mail.outbound.test").rstrip("/")
OUT=Path("artifacts"); OUT.mkdir(exist_ok=True)
CHECKS=[]; ERRORS=[]
def ok(value,label):
    assert value,label
    CHECKS.append(label); print("PASS:",label,flush=True)
def shot(page,name): page.screenshot(path=str(OUT/name),full_page=True)
def layout(page,label):
    d=page.evaluate("()=>({v:document.documentElement.clientWidth,d:document.documentElement.scrollWidth,b:document.body.scrollWidth})")
    ok(d["d"]<=d["v"]+4 and d["b"]<=d["v"]+4,label+" fits 1440px")
def assets(page,label):
    hrefs=page.locator('link[rel~="stylesheet"][href]').evaluate_all("(n)=>n.map(x=>x.href)")
    local=[x for x in hrefs if urlparse(x).netloc==urlparse(page.url).netloc]
    ok(bool(local),label+" local stylesheets")
    for href in local:
        response=page.request.get(href,timeout=20000)
        ok(response.status==200,label+" CSS loads")
    broken=page.locator("img").evaluate_all("(n)=>n.filter(x=>x.complete && x.naturalWidth===0).map(x=>x.src)")
    ok(not broken,label+" images load")

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    ctx=browser.new_context(viewport={"width":1440,"height":1000},device_scale_factor=1)
    page=ctx.new_page(); page.on("pageerror",lambda e:ERRORS.append(str(e)))
    print("[1/3] Roundcube login and Tyler session",flush=True)
    response=page.goto(BASE+"/",wait_until="domcontentloaded",timeout=30000)
    ok(response is not None and response.status in (200,302),"Outbound webmail login responds")
    page.locator('input[name="_user"]').wait_for(state="visible",timeout=20000)
    ok(page.locator('input[name="_pass"]').count()==1,"Roundcube login form is present")
    ok("Outbound Mail" in page.title(),"Roundcube product title")
    assets(page,"Roundcube login"); layout(page,"Roundcube login")
    shot(page,"outbound-login-desktop.png")
    login(page,BASE,"tyler","LhKL1o9Nm3X2")
    ok(page.locator("#taskmenu a.compose").is_visible(),"Tyler mailbox opens with Compose action")
    ok(page.locator("#taskmenu a.settings").is_visible(),"Roundcube Settings navigation is visible")
    assets(page,"Tyler mailbox"); layout(page,"Tyler mailbox")
    shot(page,"outbound-tyler-inbox-desktop.png")
    page.reload(wait_until="domcontentloaded")
    page.locator("#taskmenu a.compose").wait_for(state="visible",timeout=30000)
    ok(True,"Roundcube authenticated session survives reload")

    print("[2/3] Compose, SMTP and Sent folder",flush=True)
    page.locator("#taskmenu a.compose").click()
    page.locator("#_to").wait_for(state="visible",timeout=20000)
    page.locator("#_to").fill("jacob@outbound.test")
    page.locator("#compose-subject").fill("Outbound desktop browser review")
    page.locator("#composebody").fill("This message verifies the real Roundcube compose interface and SMTP delivery.")
    ok(page.locator("button.send").is_visible(),"Compose screen exposes Send")
    layout(page,"Compose screen"); shot(page,"outbound-compose-desktop.png")
    page.locator("button.send").click()
    page.wait_for_function("()=>document.body.innerText.includes('Message sent successfully.')",timeout=30000)
    ok(True,"Roundcube displays successful SMTP submission feedback")
    sent=page.locator("#mailboxlist a").filter(has_text="Sent").first
    sent.wait_for(state="visible",timeout=30000); sent.click()
    row=page.locator("#messagelist tr.message").filter(has_text="Outbound desktop browser review").first
    row.wait_for(state="visible",timeout=30000)
    ok(row.is_visible(),"Sent folder lists the submitted message")
    shot(page,"outbound-sent-folder-desktop.png")

    print("[3/3] Jacob mailbox, search and message reading",flush=True)
    jacob_ctx=browser.new_context(viewport={"width":1440,"height":1000},device_scale_factor=1)
    jacob=jacob_ctx.new_page(); jacob.on("pageerror",lambda e:ERRORS.append(str(e)))
    login(jacob,BASE,"jacob","595mO8DmwGeD")
    ok(jacob.locator("#taskmenu a.mail").is_visible(),"Jacob mailbox opens")
    layout(jacob,"Jacob inbox"); assets(jacob,"Jacob inbox")
    jacob.locator("#messagelist tr.message").first.wait_for(state="visible",timeout=30000)
    shot(jacob,"outbound-jacob-inbox-desktop.png")
    search=jacob.locator("#mailsearchform")
    search.fill("SSH credential rotation"); search.press("Enter")
    row=jacob.locator("#messagelist tr.message").filter(has_text="SSH credential rotation").first
    row.wait_for(state="visible",timeout=30000)
    ok(jacob.locator("#messagelist tr.message").count()==1,"Roundcube mailbox search narrows to the matching message")
    shot(jacob,"outbound-jacob-search-desktop.png")
    search.fill(""); search.press("Enter")
    jacob.wait_for_function("()=>document.querySelectorAll('#messagelist tr.message').length>=4",timeout=30000)
    body=read_message(jacob,"Mailbox migration audit receipt")
    ok("Migration receipt:" in body,"Roundcube opens and renders the real migration email")
    verify_identity_edit_roundtrip(jacob)
    ok(True,"Jacob identity settings save, reload and restore")
    ok(not ERRORS,"No uncaught browser JavaScript errors")
    report=["Outbound independent desktop Chromium review","Viewport: 1440x1000","Scope: Roundcube login/session, Tyler mailbox, compose/SMTP/Sent, Jacob inbox/search/message, identity settings round-trip","Screenshots exclude message bodies and Flag values.",*[ "PASS: "+x for x in CHECKS ],"Total checks: "+str(len(CHECKS)),"Result: PASS"]
    (OUT/"outbound-desktop-review-report.txt").write_text("\n".join(report)+"\n")
    print("OUTBOUND DESKTOP REVIEW PASS",len(CHECKS),"checks",flush=True)
    jacob_ctx.close(); ctx.close(); browser.close()
