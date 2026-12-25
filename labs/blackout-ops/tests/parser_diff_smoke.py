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

unverified_upload=session.post(
    BASE+"/upload",
    files={"file":("before-verification.jpg",b"blocked","image/jpeg")},
    allow_redirects=False,
    timeout=10
)
assert unverified_upload.status_code==302 and unverified_upload.headers.get("Location")=="/verify"

me=gql(
    "query{me{id email inviteCode verified}}"
)["me"]
assert me["inviteCode"] == user["inviteCode"] and me["verified"] is False

verified=gql(
    "mutation($code:String!){verifyAccount(inviteCode:$code){id verified}}",
    {"code":user["inviteCode"]}
)["verifyAccount"]
assert verified["verified"] is True

admin_page=session.get(BASE+"/admin",allow_redirects=False,timeout=10)
assert admin_page.status_code==302 and admin_page.headers.get("Location")=="/dashboard"

reports_denied=session.post(
    BASE+"/graphql",
    json={"query":"query{incidentReports{id title}}"},
    timeout=10
)
assert reports_denied.status_code==200 and reports_denied.json().get("errors"), reports_denied.text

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

empty_name=upload('filename=""',b"empty filename")
assert empty_name.status_code==400,(empty_name.status_code,empty_name.text)

# Express routes are case-insensitive and non-strict by default. Verify that
# the OpenResty guard also covers those equivalent upload paths.
for alias in ("/upload/", "/UPLOAD"):
    response=session.post(
        BASE+alias,
        files={"file":("blocked.svg",b"blocked","image/svg+xml")},
        timeout=15
    )
    assert response.status_code==400,(alias,response.status_code,response.text)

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
malformed=upload(f'a="hoge.png"; "filename="/{malformed_name}',marker)
assert malformed.status_code==200,(malformed.status_code,malformed.text)
malformed_get=session.get(BASE+"/files/"+malformed_name,timeout=10)
assert malformed_get.status_code==200 and malformed_get.content==marker

# The LAC source excerpt's exact allow-list is jpg, png and gif.
allowed_files = []
for extension in ("jpg", "png", "gif"):
    filename = "allowed-" + uuid.uuid4().hex[:8] + "." + extension
    response = upload(f'filename="{filename}"', marker)
    assert response.status_code == 200, (extension, response.status_code, response.text)
    saved = session.get(BASE + "/files/" + filename, timeout=10)
    assert saved.status_code == 200 and saved.content == marker
    allowed_files.append(filename)

# The independent writeup describes .jpeg as accepted, but the LAC source
# excerpt's actual allow-list omits it. Keep the implementation source-backed.
jpeg_name = "not-allowed-" + uuid.uuid4().hex[:8] + ".jpeg"
jpeg = upload(f'filename="{jpeg_name}"', marker)
assert jpeg.status_code == 400, (jpeg.status_code, jpeg.text)

upload_rows = gql("query{uploads{filename size uploadDate uploadedBy}}")["uploads"]
assert any(
    row["filename"] == allowed_files[-1]
    and row["size"] == len(marker)
    and row["uploadDate"]
    and row["uploadedBy"] == me["id"]
    for row in upload_rows
), upload_rows
assert not any(row["filename"] == jpeg_name for row in upload_rows)

print("BLACKOUT OPS MULTIPART DIFFERENTIAL SMOKE PASS")
