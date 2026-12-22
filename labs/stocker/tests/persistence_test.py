#!/usr/bin/env python3
import os
import sys
import time
import requests
import fitz

HOST=os.getenv("STOCKER_HOST","127.0.0.1")
PORT=int(os.getenv("STOCKER_HTTP_PORT","18080"))
BASE=f"http://{HOST}:{PORT}"
ORDER_MARKER="STOCKER_PERSISTENCE_ORDER"

def login(session):
    response=session.post(
        BASE+"/login",
        headers={"Host":"dev.stocker.ttp","Content-Type":"application/json"},
        json={"username":{"$ne":None},"password":{"$ne":None}},
        allow_redirects=False,
        timeout=20,
    )
    assert response.status_code in (302,303) and response.headers.get("Location")=="/stock",response.text

def wait_health():
    for _ in range(40):
        try:
            response=requests.get(BASE+"/health",headers={"Host":"dev.stocker.ttp"},timeout=5)
            if response.status_code==200:
                return
        except requests.RequestException:
            pass
        time.sleep(2)
    raise AssertionError("Development application did not become healthy after restart")

def before_restart():
    session=requests.Session()
    login(session)
    response=session.post(
        BASE+"/api/order",
        headers={"Host":"dev.stocker.ttp"},
        json={"basket":[{"title":ORDER_MARKER,"description":"Persistence acceptance","image":"red-cup.svg","price":32,"amount":1}]},
        timeout=20,
    )
    assert response.status_code==200 and response.json().get("success"),response.text
    order_id=response.json()["orderId"]
    with open("stocker-order-id.txt","w",encoding="utf-8") as handle:
        handle.write(order_id)
    print("Created persisted order:",order_id)

def after_restart():
    wait_health()
    with open("stocker-order-id.txt",encoding="utf-8") as handle:
        order_id=handle.read().strip()
    session=requests.Session()
    login(session)
    response=session.get(
        BASE+"/api/po/"+order_id,
        headers={"Host":"dev.stocker.ttp"},
        timeout=45,
    )
    assert response.status_code==200 and response.content.startswith(b"%PDF"),response.status_code
    document=fitz.open(stream=response.content,filetype="pdf")
    rendered="\n".join(page.get_text() for page in document)
    assert ORDER_MARKER in rendered,rendered[:500]
    print("Persisted MongoDB order survived restart and rendered again:",order_id)

if __name__=="__main__":
    if len(sys.argv)!=2 or sys.argv[1] not in ("before","after"):
        raise SystemExit("usage: persistence_test.py before|after")
    before_restart() if sys.argv[1]=="before" else after_restart()
