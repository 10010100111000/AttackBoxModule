from pathlib import Path
import secrets
import re
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

OUT=Path("artifacts"); OUT.mkdir(exist_ok=True)
COLLECT="http://collect.htb"; FORUM="http://forum.collect.htb"; DEV="http://developers.collect.htb"
checks=[]; errors=[]
def ok(value, label):
    assert value, label
    checks.append(label); print("PASS:",label,flush=True)
def go(page,url,label):
    response=page.goto(url,wait_until="domcontentloaded",timeout=60000)
    ok(response is not None and response.status==200,label)
def shot(page,name): page.screenshot(path=str(OUT/name),full_page=True)
def styles(page,label):
    links=page.locator('link[rel~="stylesheet"][href]').evaluate_all("(n)=>n.map(x=>x.href)")
    local=[x for x in links if urlparse(x).netloc==urlparse(page.url).netloc]
    ok(bool(local),label+" local stylesheet")
    for href in local: ok(page.request.get(href).status==200,label+" CSS loads")
def layout(page,label):
    d=page.evaluate("()=>({v:document.documentElement.clientWidth,d:document.documentElement.scrollWidth,b:document.body.scrollWidth})")
    ok(d["d"]<=d["v"]+4 and d["b"]<=d["v"]+4,label+" fits 1440px")
def no_placeholders(page,label):
    ok(page.locator('a[href="#"],a[href="javascript:void(0)"]').count()==0,label+" no placeholder links")

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    ctx=browser.new_context(viewport={"width":1440,"height":1000})
    ctx.route("https://fonts.googleapis.com/**",lambda r:r.abort())
    ctx.route("https://fonts.gstatic.com/**",lambda r:r.abort())
    page=ctx.new_page(); page.on("pageerror",lambda e:errors.append(str(e)))
    print("[1/3] Collect",flush=True)
    go(page,COLLECT+"/","Collect home"); ok("Make every integration" in page.locator("h1").first.inner_text(),"Collect hero")
    styles(page,"Collect"); layout(page,"Collect home"); no_placeholders(page,"Collect"); shot(page,"collect-home.png")
    page.get_by_role("link",name="About",exact=True).click(); ok("How we work" in page.locator("body").inner_text(),"Collect About")
    page.get_by_role("link",name="Services",exact=True).click(); ok("API Management" in page.locator("body").inner_text(),"Collect Services")
    page.get_by_role("link",name="Contact",exact=True).click()
    form=page.locator("form").filter(has=page.locator('input[name="action"][value="contact"]'))
    form.locator('input[name="name"]').fill("Desktop Review"); form.locator('input[name="email"]').fill("review@example.test")
    form.locator('textarea[name="message"]').fill("Pollution desktop browser review"); form.locator("button").click()
    ok(page.get_by_text("Your message has been recorded.",exact=True).is_visible(),"Collect contact submit")
    page.get_by_role("link",name="Register",exact=True).click()
    form=page.locator("form").filter(has=page.locator('input[name="action"][value="register"]'))
    user="browser_"+secrets.token_hex(4); password="TTP-Review-2026-Strong!"
    form.locator('[name="display_name"]').fill("Desktop Review"); form.locator('[name="username"]').fill(user); form.locator('[name="password"]').fill(password); form.locator("button").click()
    ok(page.get_by_text("Account created. You can now sign in.",exact=True).is_visible(),"Collect registration")
    form=page.locator("form").filter(has=page.locator('input[name="action"][value="login"]'))
    form.locator('[name="username"]').fill(user); form.locator('[name="password"]').fill(password); form.locator("button").click(); page.wait_for_url("**/home")
    ok("Welcome back" in page.locator("body").inner_text(),"Collect member dashboard")
    page.goto(COLLECT+"/admin"); ok("Administrator access" in page.locator("body").inner_text(),"Collect non-admin denial"); shot(page,"collect-admin-denied.png")
    page.get_by_role("link",name="Return to dashboard").click()
    signout=page.get_by_role("link",name="Sign out",exact=True)
    ok(signout.get_attribute("href")=="/logout","Collect sign-out route is wired")
    signout.click()
    page.goto(COLLECT+"/",wait_until="domcontentloaded")
    ok(page.get_by_role("link",name="Sign in",exact=True).is_visible(),"Collect logout clears session after reload")

    print("[2/3] MyBB",flush=True)
    go(page,FORUM+"/","MyBB home"); ok("Collect Employee Forum" in page.locator("body").inner_text(),"MyBB branding")
    styles(page,"MyBB"); layout(page,"MyBB"); shot(page,"forum-home.png")
    go(page,FORUM+"/member.php?action=register","MyBB registration entry")
    agree=page.locator('input[name="agree"]')
    if agree.count():
        ok(agree.is_visible(),"MyBB registration terms checkbox is visible")
        agree.click()
        page.wait_for_load_state("domcontentloaded")
        ok(page.locator('input[name="password"]').count()>=1,"MyBB agreement opens registration form")
    form=page.locator("form").filter(has=page.locator('[name="username"]')).filter(has=page.locator('[name="password"]')).first
    ok(form.count()==1 and form.locator('[name="email"]').count()==1,"MyBB registration fields")
    fu="review_"+secrets.token_hex(4); fp="TTP-Forum-Review-2026!"; email=fu+"@example.test"
    for name,value in [("username",fu),("email",email),("email2",email),("password",fp),("password2",fp)]:
        field=form.locator('[name="'+name+'"]')
        if field.count(): field.fill(value)
    submit=form.locator('input[type="submit"],button[type="submit"]').last
    ok(submit.count()==1,"MyBB register submit"); submit.click(); page.wait_for_load_state("domcontentloaded")
    body=page.locator("body").inner_text().lower()
    ok(fu.lower() in body or "successfully registered" in body or "thank you for registering" in body,"MyBB registration confirmation")
    cookies=page.context.cookies(FORUM)
    if not any(cookie["name"]=="mybbuser" and cookie["value"] for cookie in cookies):
        go(page,FORUM+"/member.php?action=login","MyBB login")
        form=page.locator("form").filter(has=page.locator('[name="username"]')).filter(has=page.locator('[name="password"]')).first
        form.locator('[name="username"]').fill(fu); form.locator('[name="password"]').fill(fp)
        form.locator('input[type="submit"],button[type="submit"]').last.click(); page.wait_for_load_state("domcontentloaded")
        cookies=page.context.cookies(FORUM)
    ok(any(cookie["name"]=="mybbuser" and cookie["value"] for cookie in cookies),"MyBB member session cookie is present")
    go(page,FORUM+"/forumdisplay.php?fid=2","MyBB employee board")
    thread=page.locator("a").filter(has_text="I had problems with the Pollution API").first
    thread.click(); page.wait_for_load_state("domcontentloaded")
    ok("I had problems with the Pollution API" in page.locator("body").inner_text(),"MyBB thread page opens")
    attachment=page.locator('a[href*="attachment.php?aid="]').first
    ok(attachment.count()==1,"MyBB thread exposes the protected attachment handler")
    shot(page,"pollution-forum-thread-desktop.png")
    direct=page.request.get(FORUM+"/uploads/proxy_history.txt"); ok(direct.status in (403,404),"MyBB blocks direct attachment URL")
    with page.expect_response(lambda response: "attachment.php?aid=" in response.url) as info: attachment.click()
    response=info.value; body=response.body()
    ok(response.status==200 and b"<items" in body,"MyBB authenticated attachment returns the real Burp XML")
    direct=page.request.get(FORUM+"/uploads/proxy_history.txt"); ok(direct.status in (403,404),"MyBB blocks direct attachment URL")
    attachment=page.locator('a[href*="attachment.php?aid="]').first; ok(attachment.count()==1,"MyBB attachment handler link")
    with page.expect_response(lambda response: "attachment.php?aid=" in response.url) as response_info: attachment.click()
    response=response_info.value; body=response.body()
    ok(response.status==200 and b"<items" in body,"MyBB authenticated attachment returns the real Burp XML")
    shot(page,"forum-thread.png")

    print("[3/3] Developer portal",flush=True)
    guest=p.request.new_context()
    ok(guest.get(DEV+"/health.php").status==401,"Developer Basic Auth required"); guest.dispose()
    dc=browser.new_context(viewport={"width":1440,"height":1000},http_credentials={"username":"developers_group","password":"r0cket","origin":DEV})
    dc.route("https://fonts.googleapis.com/**",lambda r:r.abort()); dc.route("https://fonts.gstatic.com/**",lambda r:r.abort())
    dp=dc.new_page(); dp.on("pageerror",lambda e:errors.append(str(e)))
    go(dp,DEV+"/login.php","Developer login"); styles(dp,"Developer"); ok("?>" not in dp.locator("body").inner_text(),"Developer login no PHP artifact")
    dp.locator('[name="username"]').fill("invalid-user"); dp.locator('[name="password"]').fill("invalid-password")
    dp.get_by_role("button",name="Continue").click(); ok("could not be authenticated" in dp.locator("body").inner_text(),"Developer invalid login feedback")
    dp.locator('[name="username"]').fill("developer"); dp.locator('[name="password"]').fill("DeveloperPortal2022!")
    dp.get_by_role("button",name="Continue").click(); dp.wait_for_url("**/index.php?page=home")
    ok("Integration overview" in dp.locator("body").inner_text() and "Pollution API" in dp.locator("body").inner_text(),"Developer overview")
    ok(re.search(r"TTP\{[a-z2-7]{16}\}",dp.locator("body").inner_text()) is not None,"Developer Web Flag business record")
    ok("?>" not in dp.locator("body").inner_text(),"Developer overview no PHP artifact")
    dp.locator("td code").evaluate_all("(n)=>n.forEach(x=>x.textContent='[redacted]')")
    layout(dp,"Developer overview"); shot(dp,"developer-overview-redacted.png")
    for name,heading in [("Projects","Project directory"),("API docs","API documentation"),("Status","Service status"),("Account","Developer profile")]:
        dp.get_by_role("link",name=name,exact=True).click(); ok(heading in dp.locator("body").inner_text(),"Developer "+name)
        ok("?>" not in dp.locator("body").inner_text(),"Developer "+name+" no PHP artifact")
        layout(dp,"Developer "+name); no_placeholders(dp,"Developer "+name)
        shot(dp,"developer-"+name.lower().replace(" ","-")+".png")
    dp.get_by_role("link",name="Sign out",exact=True).click(); dp.wait_for_url("**/login.php")
    dp.goto(DEV+"/index.php?page=home"); ok(dp.url.endswith("/login.php"),"Developer logout invalidates session")
    ok(not errors,"No uncaught browser JavaScript errors")
    report=["Pollution desktop Chromium review","Viewport: 1440x1000","Scope: Collect, MyBB registration/login/thread/attachment, Developer Basic Auth/login/navigation/logout","Web Flag values excluded from screenshots.",*[ "PASS: "+x for x in checks ],"Total checks: "+str(len(checks)),"Result: PASS"]
    (OUT/"pollution-desktop-review-report.txt").write_text("\n".join(report)+"\n")
    print("POLLUTION DESKTOP REVIEW PASS",len(checks),"checks",flush=True)
    dc.close(); ctx.close(); browser.close()
