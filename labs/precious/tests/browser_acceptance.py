from pathlib import Path
from playwright.sync_api import sync_playwright
import os

BASE=os.environ.get("PRECIOUS_BASE_URL","http://precious-target:8080").rstrip("/")
OUT=Path("artifacts"); OUT.mkdir(exist_ok=True)
CHECKS=[]; ERRORS=[]
def ok(value,label):
    assert value,label
    CHECKS.append(label); print("PASS:",label,flush=True)
def layout(page):
    d=page.evaluate("()=>({v:document.documentElement.clientWidth,d:document.documentElement.scrollWidth,b:document.body.scrollWidth})")
    ok(d["d"]<=d["v"]+4 and d["b"]<=d["v"]+4,"Precious fits 1440px desktop viewport")

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    context=browser.new_context(viewport={"width":1440,"height":1000},accept_downloads=True)
    page=context.new_page(); page.on("pageerror",lambda e:ERRORS.append(str(e)))
    print("[1/2] Public PDF converter",flush=True)
    response=page.goto(BASE+"/",wait_until="domcontentloaded",timeout=30000)
    ok(response is not None and response.status==200,"Precious homepage returns HTTP 200")
    ok(page.title()=="Convert Web Page to PDF","Precious page title")
    ok("Convert Web Page to PDF" in page.locator("h1").inner_text(),"Precious heading")
    form=page.locator('form[method="post"][action="/"]')
    field=form.locator('input[name="url"]')
    ok(form.count()==1 and field.get_attribute("required") is not None,"Precious URL form is required and wired")
    ok(form.locator('button[type="submit"]').inner_text().strip()=="Generate PDF","Precious Generate PDF button is visible")
    layout(page)
    page.screenshot(path=str(OUT/"precious-home-desktop.png"),full_page=True)

    field.fill("")
    form.locator("button[type=submit]").click()
    ok(field.evaluate("(el)=>!el.validity.valid"),"Browser blocks an empty URL before submission")
    field.fill("ftp://example.test")
    form.locator("button[type=submit]").click()
    page.wait_for_load_state("domcontentloaded")
    ok("You should provide a valid URL!" in page.locator("body").inner_text(),"Server returns visible unsupported-protocol feedback")

    print("[2/2] Real PDF conversion",flush=True)
    page.goto(BASE+"/",wait_until="domcontentloaded")
    field=page.locator('input[name="url"]')
    field.fill(BASE+"/")
    with page.expect_download(timeout=60000) as info:
        page.locator('button[type="submit"]').click()
    download=info.value
    ok(download.suggested_filename.endswith(".pdf"),"Normal conversion returns a PDF download")
    path=download.path()
    ok(path is not None and Path(path).stat().st_size>1000,"Generated PDF contains real document data")
    with open(path,"rb") as pdf:
        ok(pdf.read(5)==b"%PDF-","Generated file has a valid PDF signature")
    ok(not ERRORS,"No uncaught browser JavaScript errors")
    report=["Precious independent desktop Chromium review","Viewport: 1440x1000","Scope: landing page, required URL form, unsupported-protocol feedback, normal PDF conversion/download","",*[ "PASS: "+x for x in CHECKS ],"Total checks: "+str(len(CHECKS)),"Result: PASS"]
    (OUT/"precious-desktop-review-report.txt").write_text("\n".join(report)+"\n")
    print("PRECIOUS DESKTOP REVIEW PASS",len(CHECKS),"checks",flush=True)
    context.close(); browser.close()
