from pathlib import Path
from urllib.parse import urljoin, urlparse
from playwright.sync_api import sync_playwright
import struct
import zlib
import zipfile
import re
import os

BASE=os.environ.get("STRUTTED_BASE_URL","http://strutted-target").rstrip("/")
OUT=Path("artifacts"); OUT.mkdir(exist_ok=True)
CHECKS=[]; ERRORS=[]

def make_png():
    width=96; height=96
    background=(232,242,236); foreground=(53,116,94)
    rows=[]
    for y in range(height):
        row=bytearray([0])
        for x in range(width):
            head=(x-48)*(x-48)+(y-32)*(y-32)<=13*13
            body=((x-48)*(x-48))/(27*27)+((y-82)*(y-82))/(24*24)<=1
            row.extend(foreground if head or body else background)
        rows.append(bytes(row))
    def chunk(kind,data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    header=struct.pack(">IIBBBBB",width,height,8,2,0,0,0)
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",header)+chunk(b"IDAT",zlib.compress(b"".join(rows)))+chunk(b"IEND",b"")

def ok(value,label):
    assert value,label
    CHECKS.append(label); print("PASS:",label,flush=True)

def go(page,url,label,expected=200):
    response=page.goto(url,wait_until="domcontentloaded",timeout=30000)
    ok(response is not None and response.status==expected,label)
    return response

def shot(page,name):
    page.screenshot(path=str(OUT/name),full_page=True)

def layout(page,label):
    d=page.evaluate("()=>({v:document.documentElement.clientWidth,d:document.documentElement.scrollWidth,b:document.body.scrollWidth})")
    ok(d["d"]<=d["v"]+4 and d["b"]<=d["v"]+4,label+" fits 1440px desktop viewport")

def assets(page,label):
    hrefs=page.locator('link[rel~="stylesheet"][href]').evaluate_all("(n)=>n.map(x=>x.href)")
    local=[x for x in hrefs if urlparse(x).netloc==urlparse(page.url).netloc]
    ok(bool(local),label+" local stylesheet reference")
    for href in local:
        response=page.request.get(href,timeout=20000)
        ok(response.status==200,label+" stylesheet loads")

def no_placeholders(page,label):
    ok(page.locator('a[href="#"],a[href="javascript:void(0)"]').count()==0,label+" no placeholder links")

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    context=browser.new_context(viewport={"width":1440,"height":1000},device_scale_factor=1,accept_downloads=True)
    page=context.new_page()
    page.on("pageerror",lambda error:ERRORS.append(str(error)))

    print("[1/4] Public uploader and navigation",flush=True)
    go(page,BASE+"/","Strutted public uploader")
    ok("Strutted" in page.title(),"Strutted page title")
    ok("Your images, ready to share." in page.locator("h1").inner_text(),"Strutted hero heading")
    form=page.locator('form[action$="/upload.action"]')
    ok(form.count()==1 and form.locator('input[name="upload"]').count()==1,"Native multipart image upload form is present")
    ok(form.locator('input[name="upload"]').get_attribute("required") is not None,"Image selection is required")
    ok("2 MB" in page.locator("body").inner_text(),"Upload size guidance is visible")
    assets(page,"Strutted uploader"); layout(page,"Strutted uploader"); no_placeholders(page,"Strutted uploader")
    shot(page,"strutted-home-desktop.png")

    print("[2/4] Invalid and valid image upload",flush=True)
    form.locator('input[name="upload"]').set_input_files({
        "name":"not-an-image.txt","mimeType":"text/plain","buffer":b"this is not an image"
    })
    form.locator('button[type="submit"]').click()
    page.wait_for_load_state("domcontentloaded")
    print("INVALID_UPLOAD_URL",page.url,flush=True)
    print("INVALID_UPLOAD_BODY",page.locator("body").inner_text()[:1200],flush=True)
    shot(page,"strutted-invalid-upload-desktop.png")
    error=page.locator(".alert.error")
    ok(error.is_visible() and len(error.inner_text().strip())>0,"Invalid image upload returns a visible validation error")

    form=page.locator('form[action$="/upload.action"]')
    form.locator('input[name="upload"]').set_input_files({
        "name":"review-avatar.png","mimeType":"image/png","buffer":make_png()
    })
    form.locator('button[type="submit"]').click()
    page.wait_for_load_state("domcontentloaded")
    ok("Your image is ready." in page.locator("h1").inner_text(),"Valid image upload reaches the success page")
    share_field=page.locator("#share-link")
    share_url=share_field.input_value()
    match=re.search(r"/s/([a-f0-9]{8})$",share_url)
    ok(match is not None,"Upload creates a real eight-character share URL")
    preview=page.locator(".preview img")
    ok(preview.count()==1 and preview.is_visible(),"Success page displays the uploaded image preview")
    image_src=preview.get_attribute("src")
    image_response=page.request.get(urljoin(BASE+"/",image_src),timeout=20000)
    ok(image_response.status==200 and image_response.headers.get("content-type","").startswith("image/png"),"Uploaded PNG is served from the real static image route")
    ok(preview.evaluate("(img)=>img.naturalWidth==96 && img.naturalHeight==96"),"Uploaded avatar decodes at its full 96px dimensions")
    assets(page,"Upload success"); layout(page,"Upload success")
    shot(page,"strutted-upload-success-desktop.png")

    print("[3/4] Share link, direct image and copy control",flush=True)
    copy=page.get_by_role("button",name="Copy link",exact=True)
    ok(copy.is_visible(),"Copy-link control is visible")
    copy.click()
    ok(copy.inner_text().strip() in ("Copied","Select link to copy"),"Copy-link control reports copy or safe fallback state")
    share_path="/s/"+match.group(1)
    go(page,BASE+share_path,"Public share page")
    ok("Someone shared an image with you." in page.locator("h1").inner_text(),"Share page explains the image link")
    shared_image=page.locator(".preview img")
    ok(shared_image.count()==1 and shared_image.is_visible(),"Share page displays the stored image")
    ok(shared_image.evaluate("(img)=>img.naturalWidth==96"),"Shared image is decoded by the browser")
    download_link=page.locator('a[download]')
    ok(download_link.count()==1,"Share page exposes a direct image download")
    layout(page,"Share page"); shot(page,"strutted-share-page-desktop.png")

    direct=page.request.get(urljoin(BASE+"/",image_src),timeout=20000)
    ok(direct.status==200 and direct.body()==image_response.body(),"Direct image route returns the original uploaded bytes")

    go(page,BASE+"/s/00000000","Unknown share route returns 404",expected=404)
    ok("We could not find that image." in page.locator("body").inner_text(),"Unknown share renders a useful not-found page")
    shot(page,"strutted-not-found-desktop.png")

    print("[4/4] How, About, project bundle and diagnostics",flush=True)
    for route,heading,name in [
        ("/how","How it works","how"),
        ("/about","Image sharing without the friction.","about")
    ]:
        go(page,BASE+route,"Strutted "+name+" page")
        ok(heading in page.locator("h1").inner_text(),"Strutted "+name+" heading")
        assets(page,"Strutted "+name); layout(page,"Strutted "+name); no_placeholders(page,"Strutted "+name)
        shot(page,"strutted-"+name+"-desktop.png")

    with page.expect_download(timeout=30000) as info:
        page.get_by_role("link",name="Download",exact=True).click()
    bundle=info.value
    ok(bundle.suggested_filename=="strutted.zip","Project bundle download uses the expected filename")
    bundle_path=bundle.path()
    ok(bundle_path is not None and Path(bundle_path).stat().st_size>1000,"Project bundle contains real source files")
    with zipfile.ZipFile(bundle_path) as archive:
        names=set(archive.namelist())
    ok("pom.xml" in names and "src/main/resources/struts.xml" in names,"Project ZIP contains Maven and Struts source")

    ok(not ERRORS,"No uncaught browser JavaScript errors")
    report=[
        "Strutted independent desktop Chromium review",
        "Viewport: 1440x1000",
        "Scope: public uploader, invalid/valid image validation, success/share page, direct image, unknown share, How/About, project ZIP download",
        "Uses a generated synthetic avatar; no vulnerability payloads or Flags are exercised.",
        *["PASS: "+x for x in CHECKS],
        "Total checks: "+str(len(CHECKS)),
        "Result: PASS"
    ]
    (OUT/"strutted-desktop-review-report.txt").write_text("\n".join(report)+"\n",encoding="utf-8")
    print("STRUTTED DESKTOP REVIEW PASS",len(CHECKS),"checks",flush=True)
    context.close(); browser.close()
