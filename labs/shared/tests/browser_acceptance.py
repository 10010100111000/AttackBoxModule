from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
import json
import os
import re

BASE=os.environ.get("SHARED_BASE_URL","https://shared.trytopwn.test").rstrip("/")
CHECKOUT=os.environ.get("SHARED_CHECKOUT_URL","https://checkout.shared.trytopwn.test").rstrip("/")
OUT=Path("artifacts"); OUT.mkdir(exist_ok=True)
CHECKS=[]; ERRORS=[]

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
    ok(d["d"]<=d["v"]+4 and d["b"]<=d["v"]+4,label+" fits 1440px desktop viewport")

def assets(page,label):
    hrefs=page.locator('link[rel~="stylesheet"][href]').evaluate_all("(n)=>n.map(x=>x.href)")
    local=[x for x in hrefs if urlparse(x).netloc==urlparse(page.url).netloc]
    ok(bool(local),label+" local stylesheet reference")
    for href in local:
        response=page.request.get(href,timeout=20000)
        ok(response.status==200,label+" stylesheet loads")

def no_placeholders(page,label):
    ok(page.locator('a[href="#"],a[href="javascript:void(0)"]').count()==0,label+" has no placeholder links")

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    context=browser.new_context(viewport={"width":1440,"height":1000},device_scale_factor=1,ignore_https_errors=True)
    page=context.new_page()
    page.on("pageerror",lambda error:ERRORS.append(str(error)))

    print("[1/4] Storefront, categories, search and product detail",flush=True)
    go(page,BASE+"/","Shared Market homepage")
    ok("Shared Market" in page.title(),"Shared Market page title")
    ok("把日常用品" in page.locator("h1").inner_text(),"Storefront hero heading")
    assets(page,"Storefront homepage"); layout(page,"Storefront homepage"); no_placeholders(page,"Storefront homepage")
    ok(page.locator(".category-tile").count()==4,"Homepage renders all four product categories")
    ok(page.locator(".product-card").count()>=6,"Homepage renders the featured product catalogue")
    shot(page,"shared-home-desktop.png")

    search=page.locator("form.search")
    ok(search.count()==1,"Storefront search form is present")
    search.locator('input[name="q"]').fill("USB-C")
    search.locator('button[type="submit"],button').click()
    page.wait_for_load_state("domcontentloaded")
    ok("搜索结果" in page.locator("h1").inner_text(),"Search results page opens")
    ok("USBC7721" in page.locator("body").inner_text(),"Search finds the USB-C dock")
    layout(page,"Search results"); shot(page,"shared-search-desktop.png")

    go(page,BASE+"/index.php?controller=category&id_category=1","Digital accessories category")
    ok(page.locator(".product-card").count()==3,"Category page lists its three products")
    layout(page,"Category"); shot(page,"shared-category-desktop.png")

    go(page,BASE+"/index.php?controller=product&id_product=3","USB-C product detail")
    ok("USB-C 扩展坞" in page.locator("h1").inner_text(),"Product detail shows the selected product")
    ok(page.locator('form[action="/index.php?controller=cart&action=add"]').count()==1,"Product detail has the real add-to-cart form")
    assets(page,"Product detail"); layout(page,"Product detail")
    shot(page,"shared-product-desktop.png")

    print("[2/4] Cart state, quantity update and cross-host checkout",flush=True)
    add=page.locator('form[action="/index.php?controller=cart&action=add"]')
    add.locator('input[name="quantity"]').fill("2")
    add.locator('button[type="submit"]').click()
    page.wait_for_load_state("domcontentloaded")
    ok(urlparse(page.url).query.endswith("notice=added"),"Add-to-cart returns to the cart with success notice")
    ok("USBC7721" in page.locator("body").inner_text(),"Cart contains the selected product")
    quantity=page.locator('input[name="quantity[3]"]')
    ok(quantity.count()==1 and quantity.input_value()=="2","Cart quantity is initialized from the add form")
    layout(page,"Cart"); shot(page,"shared-cart-desktop.png")

    update=page.locator('form[action="/index.php?controller=cart&action=update"]')
    update.locator('input[name="quantity[3]"]').fill("3")
    update.locator('button[type="submit"]').click()
    page.wait_for_load_state("domcontentloaded")
    ok(urlparse(page.url).query.endswith("notice=updated"),"Cart quantity update returns success notice")
    ok(page.locator('input[name="quantity[3]"]').input_value()=="3","Cart persists the updated quantity")
    cookie=next((x for x in context.cookies([BASE,CHECKOUT]) if x["name"]=="custom_cart"),None)
    ok(cookie is not None and "USBC7721" in cookie["value"] and "3" in cookie["value"],"Secure cross-subdomain cart cookie contains the updated product")
    shot(page,"shared-cart-updated-desktop.png")

    checkout_link=page.locator('a[href="https://checkout.shared.trytopwn.test/"]')
    ok(checkout_link.count()==1,"Cart exposes the separate checkout host")
    go(page,CHECKOUT+"/","Separate checkout host")
    ok("确认订单" in page.locator("h1").inner_text(),"Checkout heading renders")
    ok("USBC7721" in page.locator("body").inner_text(),"Checkout receives the cart across the subdomain boundary")
    ok("$56.70" in page.locator(".checkout-total").inner_text(),"Checkout total reflects three units")
    assets(page,"Checkout"); layout(page,"Checkout")
    shot(page,"shared-checkout-desktop.png")

    payment=page.locator("form.payment-form")
    ok(payment.count()==1,"Local test-payment form is present")
    email=payment.locator('input[name="email"]')
    email.fill("not-an-email")
    ok(email.evaluate("(el)=>!el.validity.valid"),"Browser validates the checkout email field")
    payment.locator('input[name="customer_name"]').fill("Desktop Browser Review")
    email.fill("browser-review@example.test")
    payment.locator('input[name="card_number"]').fill("4111111111111111")
    payment.locator('input[name="expiry"]').fill("12/30")
    payment.locator('input[name="cvv"]').fill("123")
    payment.locator('button[type="submit"]').click()
    page.wait_for_load_state("domcontentloaded")
    ok(re.search(r"订单已提交，订单编号 #\d+",page.locator("body").inner_text()) is not None,"Checkout confirms a persisted local test order")
    ok("不会产生真实扣款" in page.locator("body").inner_text(),"Checkout clearly states no real payment is taken")
    ok(page.locator(".empty-state").is_visible(),"Successful checkout clears the checkout-side cart")
    remaining=[x for x in context.cookies([BASE,CHECKOUT]) if x["name"]=="custom_cart" and x["value"]]
    ok(not remaining,"Successful checkout expires the shared cart cookie")
    ok("4111111111111111" not in page.locator("body").inner_text(),"Checkout does not echo the full test card number")
    layout(page,"Checkout success"); shot(page,"shared-checkout-success-desktop.png")

    print("[3/4] Help, About and Contact business pages",flush=True)
    for route,heading,name in [
        ("/index.php?controller=help","帮助中心","help"),
        ("/index.php?controller=about","关于我们","about"),
        ("/index.php?controller=contact","联系我们","contact")
    ]:
        go(page,BASE+route,"Shared "+name+" page")
        ok(heading in page.locator("h1").inner_text(),"Shared "+name+" heading")
        assets(page,"Shared "+name); layout(page,"Shared "+name); no_placeholders(page,"Shared "+name)
        if name!="contact": shot(page,"shared-"+name+"-desktop.png")

    contact=page.locator("form.contact-form")
    ok(contact.count()==1,"Contact message form is present")
    contact.locator('input[name="name"]').fill("Desktop Browser Review")
    contact.locator('input[name="email"]').fill("browser-review@example.test")
    contact.locator('textarea[name="message"]').fill("Independent Shared Market desktop browser review.")
    contact.locator('button[type="submit"]').click()
    page.wait_for_load_state("domcontentloaded")
    ok("留言已提交，感谢联系 Shared Market。" in page.locator("body").inner_text(),"Contact form returns its success message")
    shot(page,"shared-contact-success-desktop.png")

    print("[4/4] Empty checkout and browser diagnostics",flush=True)
    empty=browser.new_context(viewport={"width":1440,"height":1000},ignore_https_errors=True)
    empty_page=empty.new_page()
    go(empty_page,CHECKOUT+"/","Empty checkout page")
    ok("当前没有可结算的商品" in empty_page.locator("body").inner_text(),"Checkout shows the empty-cart state without a cart cookie")
    layout(empty_page,"Empty checkout")
    empty.close()

    ok(not ERRORS,"No uncaught browser JavaScript errors")
    report=[
        "Shared Market independent desktop Chromium review",
        "Viewport: 1440x1000",
        "Scope: storefront home/catalogue/search/product, cart add/update, secure cross-subdomain checkout, local test order, Help/About/Contact",
        "Only synthetic customer and test-payment data were used; no real payment gateway is contacted.",
        *["PASS: "+x for x in CHECKS],
        "Total checks: "+str(len(CHECKS)),
        "Result: PASS"
    ]
    (OUT/"shared-desktop-review-report.txt").write_text("\n".join(report)+"\n",encoding="utf-8")
    print("SHARED DESKTOP REVIEW PASS",len(CHECKS),"checks",flush=True)
    context.close(); browser.close()
