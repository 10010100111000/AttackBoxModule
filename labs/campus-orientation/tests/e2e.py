#!/usr/bin/env python3
import http.cookiejar
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE="http://127.0.0.1:18080"
ROOT=Path(__file__).resolve().parents[3]
MANIFEST=json.loads((ROOT/"labs/campus-orientation/flags/releases/0.3.0.json").read_text())
DEFAULT_FLAG=MANIFEST["flags"]["default_credentials"]
PHONE_BINDING_FLAG=MANIFEST["flags"]["phone_binding_takeover"]
STUDENT="20261234567890"
VICTIM="20261234567891"
PASSWORD="TTP-Orientation-Changed-2026!"

def browser():
    jar=http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))

def request(opener,path,data=None):
    url=BASE+path
    if data is None:
        req=urllib.request.Request(url)
    else:
        body=urllib.parse.urlencode(data).encode()
        req=urllib.request.Request(url,data=body,headers={"Content-Type":"application/x-www-form-urlencoded"})
    with opener.open(req,timeout=10) as response:
        return response.status,response.read().decode("utf-8","replace")

def csrf(html):
    match=re.search(r'name="_csrf" value="([^"]+)"',html)
    if not match: raise AssertionError("CSRF token missing")
    return match.group(1)

def login(opener,username,password):
    _,html=request(opener,"/login")
    request(opener,"/login",{"_csrf":csrf(html),"username":username,"password":password})

def activate(opener,extra_fields=None):
    _,html=request(opener,"/activate")
    request(opener,"/activate/send",{"_csrf":csrf(html)})
    _,inbox=request(opener,"/lab/sms-inbox")
    codes=re.findall(r"验证码为\s*(\d{6})",inbox)
    if not codes: raise AssertionError("No OTP arrived in the isolated SMS inbox")
    _,html=request(opener,"/activate")
    request(opener,"/activate/verify",{"_csrf":csrf(html),"code":codes[0]})
    _,html=request(opener,"/activate")
    data={"_csrf":csrf(html),"new_password":PASSWORD,"confirm_password":PASSWORD}
    if extra_fields:data.update(extra_fields)
    request(opener,"/activate/complete",data)

def main():
    with urllib.request.urlopen(BASE+"/health",timeout=5) as response:
        assert response.status==200
        assert '"status":"ok"' in response.read().decode()

    student=browser()
    login(student,STUDENT,STUDENT[-6:])
    _,activation=request(student,"/activate")
    assert "林知远" in activation

    # The completion endpoint must only activate the account authenticated
    # by the current pre-admission session; unrelated client fields are ignored.
    activate(student,{"candidate_no":VICTIM,"phone":"13800000001"})
    _,portal=request(student,"/portal")
    assert "林知远" in portal
    assert "2026010201" in portal
    assert "周亦宁" not in portal

    # Verify the active legacy-import foothold and its account-scoped Flag.
    legacy=browser()
    login(legacy,"20261234567892","567892")
    _,legacy_portal=request(legacy,"/portal")
    assert "许明澈" in legacy_portal
    _,legacy_messages=request(legacy,"/portal/messages")
    assert DEFAULT_FLAG in legacy_messages
    assert PHONE_BINDING_FLAG not in legacy_messages

    # Complete the second Challenge through the normal browser-facing routes.
    new_phone="13800000077"
    _,phone_page=request(legacy,"/portal/phone-change")
    request(legacy,"/portal/phone-change/send",{
        "_csrf":csrf(phone_page),"new_phone":new_phone
    })
    _,inbox=request(legacy,"/lab/sms-inbox")
    phone_codes=re.findall(r"验证码为\s*(\d{6})",inbox)
    assert phone_codes, "phone-change OTP must arrive in this browser session"
    _,phone_page=request(legacy,"/portal/phone-change")
    request(legacy,"/portal/phone-change/verify",{
        "_csrf":csrf(phone_page),"new_phone":new_phone,"code":phone_codes[0]
    })
    _,phone_page=request(legacy,"/portal/phone-change")
    request(legacy,"/portal/phone-change/complete",{
        "_csrf":csrf(phone_page),"student_no":"20261234567893","new_phone":new_phone
    })

    # Use the public admission number in the ordinary password recovery flow.
    _,reset_page=request(legacy,"/forgot-password")
    request(legacy,"/forgot-password/send",{
        "_csrf":csrf(reset_page),"student_no":"20261234567893","phone":new_phone
    })
    _,inbox=request(legacy,"/lab/sms-inbox")
    reset_codes=re.findall(r"验证码为\s*(\d{6})",inbox)
    assert reset_codes, "target recovery OTP must arrive in this browser session"
    _,reset_page=request(legacy,"/forgot-password")
    _,reset_result=request(legacy,"/forgot-password/complete",{
        "_csrf":csrf(reset_page),"student_no":"20261234567893","phone":new_phone,
        "code":reset_codes[0],"new_password":"TTP-Target-Recovered-2026!",
        "confirm_password":"TTP-Target-Recovered-2026!"
    })
    assert "密码已更新" in reset_result
    _,revoked_page=request(preexisting_target,"/portal")
    assert "网上预报到登录" in revoked_page

    _,legacy_profile=request(legacy,"/portal/profile")
    assert "13800000003" in legacy_profile
    _,legacy_messages=request(legacy,"/portal/messages")
    assert PHONE_BINDING_FLAG not in legacy_messages
    target=browser()
    login(target,"20261234567893","TTP-Target-Recovered-2026!")
    _,target_portal=request(target,"/portal")
    assert "唐予安" in target_portal
    _,target_profile=request(target,"/portal/profile")
    assert new_phone in target_profile
    _,target_messages=request(target,"/portal/messages")
    assert PHONE_BINDING_FLAG in target_messages
    assert PHONE_BINDING_FLAG not in legacy_messages, "another student's private Flag must not leak into the legacy account"

    victim=browser()
    login(victim,VICTIM,VICTIM[-6:])
    _,victim_activation=request(victim,"/activate")
    assert "周亦宁" in victim_activation
    _,victim_inbox=request(victim,"/lab/sms-inbox")
    assert "验证码为" not in victim_inbox, "a student must not read another student's test SMS"

    finance=browser()
    login(finance,"finance_li","FinanceDemo2026!")
    _,staff=request(finance,"/staff/finance")
    assert "财务与绿色通道审核" in staff
    try:
        request(student,"/staff/finance")
        raise AssertionError("student session must not access finance")
    except urllib.error.HTTPError as error:
        assert error.code==403

    try:
        request(finance,"/staff/review")
        raise AssertionError("finance session must not access academic review")
    except urllib.error.HTTPError as error:
        assert error.code==403

    counselor=browser()
    login(counselor,"counselor_chen","CounselorDemo2026!")
    _,review=request(counselor,"/staff/review")
    assert "新生资料审核" in review
    _,counselor_roster=request(counselor,"/staff/students")
    assert "林知远" in counselor_roster
    assert "周亦宁" not in counselor_roster, "counselors must not see students from another department"
    try:
        request(counselor,"/staff/finance")
        raise AssertionError("counselor session must not access finance")
    except urllib.error.HTTPError as error:
        assert error.code==403

    checkin=browser()
    login(checkin,"checkin_wang","CheckinDemo2026!")
    _,checkin_page=request(checkin,"/staff/checkin")
    assert "现场报到核验" in checkin_page
    try:
        request(checkin,"/staff/finance")
        raise AssertionError("check-in session must not access finance")
    except urllib.error.HTTPError as error:
        assert error.code==403

    # The SMS inbox is available before login, but remains scoped to the
    # anonymous browser session and must not expose another session's messages.
    anonymous=browser()
    _,anonymous_inbox=request(anonymous,"/lab/sms-inbox")
    assert "当前会话暂无测试短信" in anonymous_inbox

    try:
        request(finance,"/staff/students")
        raise AssertionError("finance session must not access the general student roster")
    except urllib.error.HTTPError as error:
        assert error.code==403

    try:
        request(checkin,"/staff/students")
        raise AssertionError("check-in session must not access the general student roster")
    except urllib.error.HTTPError as error:
        assert error.code==403

    # Anonymous password recovery is available without a prior login, but
    # its OTP inbox remains isolated to that browser Session.
    anonymous_recovery=browser()
    _,reset_page=request(anonymous_recovery,"/forgot-password")
    request(anonymous_recovery,"/forgot-password/send",{
        "_csrf":csrf(reset_page),"student_no":"20261234567890","phone":"13800000099"
    })
    _,anonymous_inbox=request(anonymous_recovery,"/lab/sms-inbox")
    anonymous_codes=re.findall(r"验证码为\\s*(\\d{6})",anonymous_inbox)
    assert anonymous_codes, "anonymous recovery session must receive its own OTP"
    _,other_inbox=request(legacy,"/lab/sms-inbox")
    assert anonymous_codes[0] not in other_inbox, "another browser Session must not read anonymous recovery OTP"
    _,reset_page=request(anonymous_recovery,"/forgot-password")
    _,anonymous_result=request(anonymous_recovery,"/forgot-password/complete",{
        "_csrf":csrf(reset_page),"student_no":"20261234567890","phone":"13800000099",
        "code":anonymous_codes[0],"new_password":"TTP-Student-Recovered-2026!",
        "confirm_password":"TTP-Student-Recovered-2026!"
    })
    assert "密码已更新" in anonymous_result
    _,revoked_student_page=request(student,"/portal")
    assert "网上预报到登录" in revoked_student_page, "password reset must revoke the student's existing session"
    login(student,STUDENT,"TTP-Student-Recovered-2026!")
    _,recovered_student_portal=request(student,"/portal")
    assert "林知远" in recovered_student_portal

    print("PASS: both Challenge paths, anonymous recovery, cross-account phone takeover, target private Flag, SMS Session isolation and revocation, staff role/data boundaries")

if __name__=="__main__":
    main()
