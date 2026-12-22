#!/usr/bin/env python3
import os
import requests
host=os.getenv("STOCKER_HOST","127.0.0.1")
port=int(os.getenv("STOCKER_HTTP_PORT","18080"))
base=f"http://{host}:{port}"
s=requests.Session()
found=[]
for label in ["www","dev","admin","api","shop","mail"]:
    response=s.get(base+"/login",headers={"Host":label+".stocker.ttp"},allow_redirects=False,timeout=15)
    if response.status_code==200 and "Welcome back" in response.text:
        found.append(label)
    else:
        assert response.status_code==302 and response.headers.get("Location","").startswith("http://stocker.ttp/")
assert found==["dev"],found
print("Host-based development site discovery: PASS")
