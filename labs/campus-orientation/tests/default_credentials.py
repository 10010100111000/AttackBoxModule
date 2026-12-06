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
MANIFEST=json.loads((ROOT/"labs/campus-orientation/flags/releases/0.2.0.json").read_text())
EXPECTED_FLAG=MANIFEST["flags"]["default_credentials"]

def browser():
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

def request(opener,path,data=None):
    if data is None:
        req=urllib.request.Request(BASE+path)
    else:
        body=urllib.parse.urlencode(data).encode()
        req=urllib.request.Request(BASE+path,data=body,headers={"Content-Type":"application/x-www-form-urlencoded"})
    with opener.open(req,timeout=10) as response:
        return response.status,response.read().decode("utf-8","replace"),response.geturl()

def csrf(html):
    match=re.search(r'name="_csrf" value="([^"]+)"',html)
    if not match:
        raise AssertionError("CSRF token missing")
    return match.group(1)

def main():
    _,guide,_=request(browser(),"/guide")
    assert "后六位" in guide
    _,roster,_=request(browser(),"/admission-roster")
    accounts=re.findall(r'<code class="login-id">(\d+)</code>',roster)
    assert len(accounts)>=5, "public synthetic roster should provide multiple admission accounts"

    active_accounts=[]
    for username in accounts:
        opener=browser()
        _,login_page,_=request(opener,"/login")
        try:
            _,landing,url=request(opener,"/login",{
                "_csrf":csrf(login_page),
                "username":username,
                "password":username[-6:]
            })
        except urllib.error.HTTPError as error:
            assert error.code==401, "wrong derived credentials should be rejected uniformly"
            continue
        if url.endswith("/portal"):
            active_accounts.append((username,opener,landing))
        else:
            assert url.endswith("/activate"), "pending accounts must remain restricted to activation"

    assert len(active_accounts)==1, "only the synthetic legacy-import account should remain active with its default password"
    username,opener,portal=active_accounts[0]
    assert username=="20261234567892"
    assert "许明澈" in portal
    _,messages,_=request(opener,"/portal/messages")
    assert EXPECTED_FLAG in messages, "the authenticated student's own system message must contain the fixed Flag"

    # The same initial-password pattern must not grant access to an unrelated
    # staff role or allow pending students to skip the OTP activation state.
    pending=browser()
    _,login_page,_=request(pending,"/login")
    _,activation,url=request(pending,"/login",{
        "_csrf":csrf(login_page),
        "username":"20261234567890",
        "password":"567890"
    })
    assert url.endswith("/activate")
    _,restricted,url=request(pending,"/portal")
    assert url.endswith("/activate")
    assert "林知远" in restricted

    print("PASS: public account discovery, predictable default credential, legacy active account and private message Flag")

if __name__=="__main__":
    main()
