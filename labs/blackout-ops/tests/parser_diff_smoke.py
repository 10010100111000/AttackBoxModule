#!/usr/bin/env python3
import os
import uuid
import requests

BASE=os.environ.get("TARGET_URL","http://blackout-ops-target:1337").rstrip("/")
session=requests.Session()

def gql(query,variables=None):
    response=session.post(BASE+"/graphql",json={"query":query,"variables":variables or {}},timeout=15)
    response.raise_for_status()
    data=response.json()
    assert "errors" not in data,data.get("errors")
    return data["data"]

schema=gql(
    "query{userType:__type(name:\"User\"){fields{name}} queryType:__type(name:\"Query\"){fields{name}}}"
)
user_fields={field["name"] for field in schema["userType"]["fields"]}
query_fields={field["name"] for field in schema["queryType"]["fields"]}
assert "inviteCode" in user_fields and "user" in query_fields

email="parser-"+uuid.uuid4().hex[:8]+"@blackout.ttp"
password="Blackout-Ops-2026"
user=gql(
    "mutation($email:String!,$password:String!){register(email:$email,password:$password){id email inviteCode verified}}",
    {"email":email,"password":password}
)["register"]
assert user["verified"] is False and len(user["inviteCode"])==8

lookup=gql(
    "query($email:String!){user(email:$email){id email inviteCode verified}}",
    {"email":email}
)["user"]
assert lookup["inviteCode"] == user["inviteCode"]

login=gql(
    "mutation($email:String!,$password:String!){login(email:$email,password:$password){id verified}}",
    {"email":email,"password":password}
)["login"]
assert login["verified"] is False

me=gql(
    "query{me{id email inviteCode verified}}"
)["me"]
assert me["inviteCode"] == user["inviteCode"] and me["verified"] is False

verified=gql(
    "mutation($code:String!){verifyAccount(inviteCode:$code){id verified}}",
    {"code":user["inviteCode"]}
)["verifyAccount"]
assert verified["verified"] is True

def upload(parameters,body):
    boundary="----BlackoutParser"+uuid.uuid4().hex
    payload=(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; {parameters}\r\n'
        "Content-Type: image/png\r\n\r\n"
    ).encode()+body+f"\r\n--{boundary}--\r\n".encode()
    return session.post(
        BASE+"/upload",
        data=payload,
        headers={"Content-Type":f"multipart/form-data; boundary={boundary}"},
        timeout=15
    )

blocked=upload('filename="blocked.svg"',b"blocked")
assert blocked.status_code==400,(blocked.status_code,blocked.text)

marker=b"BLACKOUT_MULTIPART_PARSER_PROOF"
duplicate_name="duplicate-"+uuid.uuid4().hex[:8]+".svg"
duplicate=upload(f'filename="image.png"; filename="{duplicate_name}"',marker)
assert duplicate.status_code==200,(duplicate.status_code,duplicate.text)
duplicate_get=session.get(BASE+"/files/"+duplicate_name,timeout=10)
assert duplicate_get.status_code==200 and duplicate_get.content==marker

extended_name="extended-"+uuid.uuid4().hex[:8]+".svg"
extended=upload(f"filename=\"image.png\"; filename*=UTF-8''{extended_name}",marker)
assert extended.status_code==200,(extended.status_code,extended.text)
extended_get=session.get(BASE+"/files/"+extended_name,timeout=10)
assert extended_get.status_code==200 and extended_get.content==marker

# LAC source excerpt: the quoted parameter name is ignored by the Lua regex,
# while the legacy Busboy parameter parser still emits the file under this name.
malformed_name="malformed-"+uuid.uuid4().hex[:8]+".svg"
malformed=upload(f'a="hoge.png"; "filename"=/{malformed_name}',marker)
assert malformed.status_code==200,(malformed.status_code,malformed.text)
malformed_get=session.get(BASE+"/files/"+malformed_name,timeout=10)
assert malformed_get.status_code==200 and malformed_get.content==marker

# A normal image-extension upload also works; the proxy checks only the name.
plain_name="plain-"+uuid.uuid4().hex[:8]+".jpg"
plain=upload(f'filename="{plain_name}"',marker)
assert plain.status_code==200,(plain.status_code,plain.text)
plain_get=session.get(BASE+"/files/"+plain_name,timeout=10)
assert plain_get.status_code==200 and plain_get.content==marker

print("BLACKOUT OPS MULTIPART DIFFERENTIAL SMOKE PASS")
