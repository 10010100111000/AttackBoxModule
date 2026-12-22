#!/usr/bin/env python3
import os
import requests
import fitz

host=os.getenv("STOCKER_HOST","127.0.0.1")
port=int(os.getenv("STOCKER_HTTP_PORT","18080"))
base=f"http://{host}:{port}"
session=requests.Session()

page=session.get(base+"/login",headers={"Host":"dev.stocker.ttp"},timeout=20)
assert page.status_code==200
assert page.headers.get("X-Powered-By")=="Express",page.headers

login=session.post(base+"/login",headers={"Host":"dev.stocker.ttp","Content-Type":"application/json"},
    json={"username":{"$ne":None},"password":{"$ne":None}},allow_redirects=False,timeout=20)
assert login.status_code in (302,303) and login.headers.get("Location")=="/stock",login.text

order=session.post(base+"/api/order",headers={"Host":"dev.stocker.ttp"},
    json={"basket":[{"title":"Metadata check","price":32,"amount":1}]},timeout=20)
assert order.status_code==200 and order.json().get("success"),order.text
response=session.get(base+order.json()["url"],headers={"Host":"dev.stocker.ttp"},timeout=45)
assert response.status_code==200 and response.content.startswith(b"%PDF")
metadata=fitz.open(stream=response.content,filetype="pdf").metadata
assert "Chromium" in (metadata.get("creator") or "") or "Chromium" in (metadata.get("producer") or ""),metadata
print("Express response fingerprint and Chromium PDF metadata Quiz evidence: PASS")
