#!/usr/bin/env python3
import requests
import os
host=os.getenv("STOCKER_HOST","127.0.0.1")
port=int(os.getenv("STOCKER_HTTP_PORT","18080"))
base=f"http://{host}:{port}"
s=requests.Session()
r=s.post(base+"/login",headers={"Host":"dev.stocker.ttp","Content-Type":"application/json"},json={"username":{"$ne":None},"password":{"$ne":None}},allow_redirects=False,timeout=20)
assert r.status_code in (302,303) and r.headers.get("Location")=="/stock",(r.status_code,r.text)
p=s.get(base+"/api/products",headers={"Host":"dev.stocker.ttp"},timeout=20)
assert p.status_code==200 and len(p.json())==4,p.text
print("NoSQL authentication and catalog acceptance: PASS")
