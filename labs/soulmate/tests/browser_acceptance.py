from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
import struct
import zlib
import os
import secrets

BASE=os.environ.get("SOULMATE_BASE_URL","http://soulmate.trytopwn.test").rstrip("/")
FTP=os.environ.get("SOULMATE_FTP_URL","http://ftp.soulmate.trytopwn.test").rstrip("/")
OUT=Path("artifacts"); OUT.mkdir(exist_ok=True)
CHECKS=[]; ERRORS=[]
def make_png():
    width=96
    height=96
    background=(232,242,236)
    foreground=(53,116,94)
    rows=[]
    for y in range(height):
        row=bytearray([0])
        for x in range(width):
            head=(x-48)*(x-48)+(y-32)*(y-32)<=13*13
            body=((x-48)*(x-48))/(27*27)+((y-82)*(y-82))/(24*24)<=1
            color=foreground if head or body else background
            row.extend(color)
        rows.append(bytes(row))
    def chunk(kind,data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    header=struct.pack(">IIBBBBB",width,height,8,2,0,0,0)
    return b"\\x89PNG\\r\\n\\x1a\\n"+chunk(b"IHDR",header)+chunk(b"IDAT",zlib.compress(b"".join(rows)))+chunk(b"IEND",b"")

def ok(value,label):
    assert value,label
    CHECKS.append(label); print("PASS:",label,flush=True)

def go(page,url,label):
    response=page.goto(url,wait_until="domcontentloaded",timeout=30000)
    ok(response is not None and response.status==200,label)
    return response

def shot(page,name):
    page.screenshot(path=str(OUT/name),full_page=True)

def layout(page,label):
    d=page.evaluate("()=>({v:document.documentElement.clientWidth,d:document.documentElement.scrollWidth,b:document.body.scrollWidth})")
    ok(d["d"]<=d["v"]+4 and d["b"]<=d["v"]+4,label+" fits viewport")

def assets(page,label):
    hrefs=page.locator('link[rel~="stylesheet"][href]').evaluate_all("(n)=>n.map(x=>x.href)")
    local=[x for x in hrefs if urlparse(x).netloc==urlparse(page.url).netloc]
    ok(bool(local),label+" local stylesheet reference")
    for href in local:
        response=page.request.get(href,timeout=20000)
        ok(response.status==200,label+" stylesheet loads")

def no_placeholders(page,label):
    count=page.locator('a[href="#"],a[href="javascript:void(0)"]').count()
    ok(count==0,label+" no placeholder links")

def csrf(page):
    token=page.locator('input[name="csrf_token"]').first
    ok(token.count()==1 and bool(token.get_attribute("value")), "CSRF token is rendered")
    return token.get_attribute("value")

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    context=browser.new_context(viewport={"width":1440,"height":1000},device_scale_factor=1,accept_downloads=True)
    page=context.new_page()
    page.on("pageerror",lambda error:ERRORS.append(str(error)))

    print("[1/4] Soulmate public site and registration",flush=True)
    go(page,BASE+"/","Soulmate homepage")
    ok("Soulmate" in page.title(),"Soulmate document title")
    ok("Meet someone who feels like" in page.locator("h1").inner_text(),"Soulmate hero copy")
    assets(page,"Soulmate homepage"); layout(page,"Soulmate homepage"); no_placeholders(page,"Soulmate homepage")
    ok(page.get_by_role("link",name="Create account",exact=True).is_visible(),"Public homepage exposes account registration")
    ok(page.get_by_role("link",name="Sign in",exact=True).is_visible(),"Public homepage exposes sign-in")
    shot(page,"soulmate-home-desktop.png")

    page.get_by_role("link",name="Create account",exact=True).click()
    page.wait_for_url("**/register.php",timeout=10000)
    ok(page.locator("h2").filter(has_text="Create your account").is_visible(),"Registration form opens")
    form=page.locator('form[action="/register.php"]')
    username="review_"+secrets.token_hex(4)
    password="TTP-Soulmate-Review-2026!"
    form.locator('input[name="username"]').fill(username)
    form.locator('input[name="name"]').fill("Desktop Review Member")
    form.locator('input[name="password"]').fill(password)
    ok(form.locator('input[name="username"]').get_attribute("minlength")=="3","Registration username minimum is exposed")
    ok(form.locator('input[name="password"]').get_attribute("minlength")=="12","Registration password minimum is exposed")
    assets(page,"Registration"); layout(page,"Registration"); shot(page,"soulmate-register-desktop.png")
    form.locator('button[type="submit"]').click()
    page.wait_for_url("**/login?registered=1",timeout=15000)
    ok("Your account has been created. Sign in to continue." in page.locator("body").inner_text(),"Registration confirmation is visible")

    print("[2/4] Sign-in, dashboard and profile validation",flush=True)
    login=page.locator('form[action="/login.php"]')
    ok(login.count()==1,"Login form is present after registration")
    login.locator('input[name="username"]').fill(username)
    login.locator('input[name="password"]').fill("wrong-password")
    login.locator('button[type="submit"]').click()
    page.wait_for_load_state("domcontentloaded")
    ok("The username or password was not recognised." in page.locator("body").inner_text(),"Invalid login displays clear feedback")
    shot(page,"soulmate-login-error-desktop.png")

    login=page.locator('form[action="/login.php"]')
    login.locator('input[name="username"]').fill(username)
    login.locator('input[name="password"]').fill(password)
    login.locator('button[type="submit"]').click()
    page.wait_for_url("**/profile.php",timeout=15000)
    ok(page.get_by_role("button",name="Sign out",exact=True).is_visible(),"Authenticated navigation exposes sign-out")
    ok(page.get_by_role("link",name="Dashboard",exact=True).is_visible(),"Authenticated navigation exposes dashboard")
    assets(page,"Profile"); layout(page,"Profile"); shot(page,"soulmate-profile-initial-desktop.png")

    page.get_by_role("link",name="Dashboard",exact=True).click()
    page.wait_for_url("**/dashboard.php")
    ok("Welcome back, Desktop Review Member." in page.locator("body").inner_text(),"Dashboard displays the authenticated account")
    ok(username in page.locator("body").inner_text(),"Dashboard displays the account username")
    details=page.locator(".profile-details > div")
    ok(details.count()==4,"Dashboard renders four account detail rows")
    ok(details.nth(0).locator("span").inner_text()=="Username" and details.nth(0).locator("strong").inner_text()==username,"Dashboard separates username label and value")
    ok(details.nth(1).locator("span").inner_text()=="Member since" and details.nth(1).locator("strong").inner_text()!="","Dashboard separates membership date label and value")
    layout(page,"Dashboard"); shot(page,"soulmate-dashboard-desktop.png")

    print("[3/4] Profile update and image upload",flush=True)
    page.get_by_role("link",name="My profile",exact=True).click()
    page.wait_for_url("**/profile.php")
    form=page.locator('form[action="/profile.php"]')
    def fill_profile():
        form.locator('input[name="name"]').fill("Desktop Review Updated")
        form.locator('textarea[name="bio"]').fill("A desktop browser acceptance profile.")
        form.locator('input[name="interests"]').fill("testing, security, design")
        form.locator('input[name="phone"]').fill("+1 202 555 0147")
    fill_profile()
    form.locator('input[name="profile_pic"]').set_input_files({
        "name":"not-an-image.txt","mimeType":"text/plain","buffer":b"not an image"
    })
    form.locator('button[type="submit"]').click()
    page.wait_for_load_state("domcontentloaded")
    ok("Only JPEG, PNG, GIF and WebP profile images are accepted." in page.locator("body").inner_text(),"Invalid profile image is rejected with feedback")

    form=page.locator('form[action="/profile.php"]')
    fill_profile()
    form.locator('input[name="profile_pic"]').set_input_files({
        "name":"review-avatar.png","mimeType":"image/png","buffer":make_png()
    })
    form.locator('button[type="submit"]').click()
    page.wait_for_load_state("domcontentloaded")
    ok("Your profile changes have been saved." in page.locator("body").inner_text(),"Profile update returns success feedback")
    ok("Desktop Review Updated" in page.locator("body").inner_text(),"Updated profile name is rendered")
    ok(page.locator('input[name="interests"]').input_value()=="testing, security, design","Updated interests are retained in the profile form")
    ok(page.locator('textarea[name="bio"]').input_value()=="A desktop browser acceptance profile.","Updated bio is retained in the profile form")
    ok(page.locator('input[name="phone"]').input_value()=="+1 202 555 0147","Updated phone is retained in the profile form")
    image=page.locator("img.profile-preview-image")
    ok(image.count()==1 and image.is_visible(),"Uploaded image appears in the profile preview")
    ok(image.evaluate("(img)=>img.naturalWidth==96 && img.naturalHeight==96"),"Uploaded synthetic avatar decodes at its full 96px dimensions")
    image_src=image.get_attribute("src")
    ok(bool(image_src and image_src.startswith("/assets/images/profiles/")),"Profile image uses the stored public asset path")
    image_response=page.request.get(BASE+image_src,timeout=20000)
    ok(image_response.status==200 and image_response.headers.get("content-type","").startswith("image/png"),"Uploaded profile image is served as PNG")
    assets(page,"Updated profile"); layout(page,"Updated profile")
    shot(page,"soulmate-profile-updated-desktop.png")

    print("[4/4] Logout, access control, responsive layout and CrushFTP WebInterface",flush=True)
    signout=page.get_by_role("button",name="Sign out",exact=True)
    ok(signout.locator("xpath=..").evaluate("(el)=>el.tagName.toLowerCase()")=="form","Sign-out is a POST form")
    signout.click()
    page.wait_for_url("**/login",timeout=15000)
    ok(page.locator('form[action="/login.php"]').is_visible(),"Logout returns to the sign-in page")
    page.goto(BASE+"/dashboard.php",wait_until="domcontentloaded")
    ok(urlparse(page.url).path=="/login","Unauthenticated dashboard access returns to sign-in")
    page.goto(BASE+"/profile.php",wait_until="domcontentloaded")
    ok(urlparse(page.url).path=="/login","Unauthenticated profile access returns to sign-in")

    ftp=browser.new_context(viewport={"width":1440,"height":1000},device_scale_factor=1)
    ftp_page=ftp.new_page()
    ftp_page.on("pageerror",lambda error:ERRORS.append(str(error)))
    response=ftp_page.goto(FTP+"/",wait_until="domcontentloaded",timeout=60000)
    ok(response is not None and response.status==200,"CrushFTP virtual-host login page responds")
    title=ftp_page.title().strip()
    body=ftp_page.locator("body").inner_text().strip()
    ok(bool(title) and len(body)>20,"CrushFTP WebInterface renders its real login screen")
    ok(ftp_page.locator('input[type="password"]').count()>=1,"CrushFTP login exposes a password control")
    layout(ftp_page,"CrushFTP login")
    shot(ftp_page,"soulmate-crushftp-login-desktop.png")

    ok(not ERRORS,"No uncaught browser JavaScript errors")
    report=[
        "Soulmate independent desktop Chromium review",
        "Viewport: 1440x1000",
        "Scope: public dating-site homepage, registration, invalid/valid login, dashboard, profile validation and image upload, logout/session enforcement, real CrushFTP login page",
        "Only a generated test account and synthetic profile image were used.",
        *["PASS: "+x for x in CHECKS],
        "Total checks: "+str(len(CHECKS)),
        "Result: PASS"
    ]
    (OUT/"soulmate-desktop-review-report.txt").write_text("\n".join(report)+"\n",encoding="utf-8")
    print("SOULMATE DESKTOP REVIEW PASS",len(CHECKS),"checks",flush=True)
    ftp.close(); context.close(); browser.close()
