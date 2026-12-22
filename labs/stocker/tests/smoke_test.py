#!/usr/bin/env python3
import os
import requests
import fitz

HOST=os.getenv("STOCKER_HOST","127.0.0.1")
HTTP=int(os.getenv("STOCKER_HTTP_PORT","18080"))
BASE=f"http://{HOST}:{HTTP}"

def main():
    s=requests.Session()
    ip=s.get(BASE+"/",allow_redirects=False,timeout=20)
    assert ip.status_code==302 and ip.headers["Location"].startswith("http://stocker.ttp/")
    public=s.get(BASE+"/",headers={"Host":"stocker.ttp"},timeout=20)
    assert public.status_code==200 and "Make room for" in public.text
    assert s.get(BASE+"/site.css",headers={"Host":"stocker.ttp"}).status_code==200
    login=s.get(BASE+"/login",headers={"Host":"dev.stocker.ttp"},timeout=20)
    assert login.status_code==200 and "Welcome back" in login.text
    print("Stocker public pages and development login: PASS")

if __name__=="__main__":
    main()
