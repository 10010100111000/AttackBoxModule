#!/usr/bin/env python3
import http.cookiejar
import re
import urllib.parse
import urllib.request

BASE="http://127.0.0.1:18080"
jar=http.cookiejar.CookieJar()
opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
with opener.open(BASE+"/login",timeout=10) as response:
    html=response.read().decode()
token=re.search(r'name="_csrf" value="([^"]+)"',html).group(1)
data=urllib.parse.urlencode({"_csrf":token,"username":"20261234567890","password":"TTP-Orientation-Changed-2026!"}).encode()
with opener.open(urllib.request.Request(BASE+"/login",data=data,headers={"Content-Type":"application/x-www-form-urlencoded"}),timeout=10) as response:
    response.read()
with opener.open(BASE+"/portal",timeout=10) as response:
    page=response.read().decode()
assert "林知远" in page
assert "2026010201" in page
print("PASS: activated account and student records persist after container restart")
