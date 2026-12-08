from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

BASE="http://bike-target:80"
OUT=Path("artifacts"); OUT.mkdir(exist_ok=True)
checks=[]; errors=[]
def ok(value,label):
    assert value,label
    checks.append(label); print("PASS:",label,flush=True)

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    context=browser.new_context(viewport={"width":1440,"height":1000},device_scale_factor=1)
    page=context.new_page()
    page.on("pageerror",lambda error:errors.append(str(error)))
    response=page.goto(BASE+"/",wait_until="domcontentloaded",timeout=30000)
    ok(response is not None and response.status==200,"Bike landing page returns HTTP 200")
    ok("Bike | Under Construction" in page.title(),"Bike document title is correct")
    ok("Hello, there" in page.locator("h1").inner_text(),"Bike hero heading is visible")
    ok("WE CAN LET YOU KNOW ONCE WE ARE UP AND RUNNING." in page.locator("body").inner_text(),"Bike subscription copy is visible")
    styles=page.locator('link[rel~="stylesheet"][href]').evaluate_all("(nodes)=>nodes.map(n=>n.href)")
    local=[href for href in styles if urlparse(href).netloc==urlparse(page.url).netloc]
    ok(bool(local),"Bike references a local stylesheet")
    for href in local:
        css=page.request.get(href)
        ok(css.status==200 and "text/css" in css.headers.get("content-type",""),"Bike stylesheet loads")
        ok(len(css.body())>500,"Bike stylesheet is not empty")
    form=page.locator('form[action="/"][method="POST"]')
    ok(form.count()==1,"Bike exposes one real POST subscription form")
    email=form.locator('input[name="email"]')
    ok(email.count()==1 and email.get_attribute("required") is not None,"Subscription field is required")
    ok(form.locator('button[type="submit"]').inner_text().strip()=="SUBMIT","Subscription submit control is visible")
    metrics=page.evaluate("()=>({v:document.documentElement.clientWidth,d:document.documentElement.scrollWidth,b:document.body.scrollWidth})")
    ok(metrics["d"]<=metrics["v"]+4 and metrics["b"]<=metrics["v"]+4,"Bike has no horizontal overflow at 1440px")
    page.screenshot(path=str(OUT/"bike-home-desktop.png"),full_page=True)
    email.fill("desktop-review@example.test")
    form.locator('button[type="submit"]').click()
    ok("We will contact you at: desktop-review@example.test" in page.locator("body").inner_text(),"Bike normal subscription POST renders submitted value")
    ok(page.locator(".result").is_visible(),"Bike displays a visible submission result")
    page.screenshot(path=str(OUT/"bike-submit-desktop.png"),full_page=True)
    ok(not errors,"Bike has no uncaught browser JavaScript errors")
    report=["Bike independent desktop Chromium review","Viewport: 1440x1000","Scope: landing page, local CSS, required form, normal POST result","",*[ "PASS: "+x for x in checks ],"Total checks: "+str(len(checks)),"Result: PASS"]
    (OUT/"bike-desktop-review-report.txt").write_text("\n".join(report)+"\n")
    print("BIKE DESKTOP REVIEW PASS",len(checks),"checks",flush=True)
    context.close(); browser.close()
