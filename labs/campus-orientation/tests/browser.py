#!/usr/bin/env python3
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE="http://127.0.0.1:18080"
ARTIFACTS=Path("artifacts")
ARTIFACTS.mkdir(exist_ok=True)

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    context=browser.new_context(viewport={"width":1440,"height":1000})
    page=context.new_page()
    page.goto(BASE+"/",wait_until="networkidle")
    assert page.get_by_role("heading",name="欢迎来到 TTP 学院").is_visible()
    assert page.get_by_role("link",name="查看报到指南").is_visible()
    page.get_by_role("link",name="查看报到指南").click()
    page.wait_for_url("**/guide")
    assert page.get_by_role("heading",name="新生入学报到指南").is_visible()
    page.get_by_role("link",name="常见问题").click()
    page.wait_for_url("**/faq")
    assert page.get_by_text("暂时无法缴清学费怎么办？").is_visible()
    page.get_by_role("link",name="新生登录").click()
    page.wait_for_url("**/login")
    page.locator("input[name=username]").fill("20261234567890")
    page.locator("input[name=password]").fill("TTP-Orientation-Changed-2026!")
    page.get_by_role("button",name="登录").click()
    page.wait_for_url("**/portal")
    assert page.get_by_role("heading",name="你好，林知远").is_visible()
    page.get_by_role("link",name="手机号变更").click()
    page.wait_for_url("**/portal/phone-change")
    assert page.get_by_role("heading",name="手机号变更申请").is_visible()
    assert page.locator("input[name=new_phone]").count() >= 2
    page.get_by_role("link",name="资料确认").click()
    page.wait_for_url("**/portal/profile")
    assert page.get_by_role("heading",name="新生个人资料确认").is_visible()
    page.locator("input[name=email]").fill("student@example.test")
    page.locator("input[name=guardian_name]").fill("林先生")
    page.locator("input[name=guardian_phone]").fill("13800000009")
    page.get_by_role("button",name="保存资料").click()
    page.wait_for_url("**/portal")
    page.get_by_role("link",name="抵校登记").click()
    page.wait_for_url("**/portal/arrival")
    page.locator("select[name=arrival_method]").select_option("火车")
    page.locator("input[name=arrival_at]").fill("2026-09-06T10:00")
    page.locator("input[name=companion_count]").fill("1")
    page.get_by_role("button",name="保存行程").click()
    page.wait_for_url("**/portal")
    page.get_by_role("link",name="绿色通道").click()
    page.wait_for_url("**/portal/green-channel")
    page.locator("textarea[name=reason]").fill("家庭暂时遇到困难，需要申请缓缴学费并提交相关材料。")
    page.get_by_role("button",name="提交申请").click()
    page.wait_for_url("**/portal/green-channel")
    assert page.get_by_text("家庭暂时遇到困难").is_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.screenshot(path=str(ARTIFACTS/"campus-orientation-student-desktop.png"),full_page=True)

    staff_context=browser.new_context(viewport={"width":1440,"height":1000})
    staff=staff_context.new_page()
    staff.goto(BASE+"/login",wait_until="networkidle")
    staff.locator("input[name=username]").fill("finance_li")
    staff.locator("input[name=password]").fill("FinanceDemo2026!")
    staff.get_by_role("button",name="登录").click()
    staff.wait_for_url("**/staff")
    assert staff.get_by_role("link",name="新生名单",exact=True).count() == 0
    staff.get_by_role("link",name="财务审核",exact=True).click()
    staff.wait_for_url("**/staff/finance")
    assert staff.get_by_role("heading",name="财务与绿色通道审核").is_visible()
    staff.screenshot(path=str(ARTIFACTS/"campus-orientation-finance-desktop.png"),full_page=True)
    staff_context.close()

    recovery_context=browser.new_context(viewport={"width":1280,"height":900})
    recovery=recovery_context.new_page()
    recovery.goto(BASE+"/login",wait_until="networkidle")
    recovery.get_by_role("link",name="忘记密码？通过绑定手机号找回").click()
    recovery.wait_for_url("**/forgot-password")
    assert recovery.get_by_role("heading",name="找回迎新账号密码").is_visible()
    assert recovery.locator("input[name=student_no]").count() == 2
    assert recovery.locator("input[name=phone]").count() == 2
    recovery.screenshot(path=str(ARTIFACTS/"campus-orientation-recovery-desktop.png"),full_page=True)
    recovery_context.close()

    mobile_context=browser.new_context(viewport={"width":390,"height":844},device_scale_factor=1,is_mobile=True,has_touch=True)
    mobile=mobile_context.new_page()
    mobile.goto(BASE+"/",wait_until="networkidle")
    assert mobile.get_by_role("heading",name="欢迎来到 TTP 学院").is_visible()
    assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    mobile.get_by_role("link",name="新生登录").click()
    mobile.wait_for_url("**/login")
    assert mobile.locator("input[name=username]").is_visible()
    assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    mobile.screenshot(path=str(ARTIFACTS/"campus-orientation-mobile.png"),full_page=True)
    mobile.get_by_role("link",name="忘记密码？通过绑定手机号找回").click()
    mobile.wait_for_url("**/forgot-password")
    assert mobile.get_by_role("heading",name="找回迎新账号密码").is_visible()
    assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    mobile.screenshot(path=str(ARTIFACTS/"campus-orientation-recovery-mobile.png"),full_page=True)

    mobile.goto(BASE+"/login",wait_until="networkidle")
    mobile.locator("input[name=username]").fill("20261234567890")
    mobile.locator("input[name=password]").fill("TTP-Orientation-Changed-2026!")
    mobile.get_by_role("button",name="登录").click()
    mobile.wait_for_url("**/portal")
    mobile_pages=[
        ("/portal/messages","我的迎新通知"),
        ("/portal/profile","新生个人资料确认"),
        ("/portal/phone-change","手机号变更申请"),
        ("/portal/arrival","抵校行程登记"),
        ("/portal/green-channel","绿色通道")
    ]
    for route,heading in mobile_pages:
        mobile.goto(BASE+route,wait_until="networkidle")
        assert mobile.get_by_role("heading",name=heading).is_visible(), route
        assert mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), route
        if route=="/portal/phone-change":
            mobile.screenshot(path=str(ARTIFACTS/"campus-orientation-mobile-phone-change.png"),full_page=True)
        if route=="/portal/green-channel":
            mobile.screenshot(path=str(ARTIFACTS/"campus-orientation-mobile-green-channel.png"),full_page=True)
    mobile_context.close()

    mobile_staff=[
        ("finance_li","FinanceDemo2026!","/staff/finance","财务与绿色通道审核"),
        ("counselor_chen","CounselorDemo2026!","/staff/review","新生资料审核"),
        ("checkin_wang","CheckinDemo2026!","/staff/checkin","现场报到核验"),
        ("orientation_admin","OrientationAdmin2026!","/staff/audit","工作人员操作审计")
    ]
    for username,password,route,heading in mobile_staff:
        staff_mobile_context=browser.new_context(viewport={"width":390,"height":844},device_scale_factor=1,is_mobile=True,has_touch=True)
        staff_mobile=staff_mobile_context.new_page()
        staff_mobile.goto(BASE+"/login",wait_until="networkidle")
        staff_mobile.locator("input[name=username]").fill(username)
        staff_mobile.locator("input[name=password]").fill(password)
        staff_mobile.get_by_role("button",name="登录").click()
        staff_mobile.wait_for_url("**/staff")
        staff_mobile.goto(BASE+route,wait_until="networkidle")
        assert staff_mobile.get_by_role("heading",name=heading).is_visible(), route
        assert staff_mobile.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), route
        staff_mobile.screenshot(path=str(ARTIFACTS/("campus-orientation-mobile-"+username+".png")),full_page=True)
        staff_mobile_context.close()
    context.close()
    browser.close()

print("PASS: desktop Chromium navigation, student workflows and finance staff UI")
