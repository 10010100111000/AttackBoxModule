#!/usr/bin/env python3
import os
import time
import uuid
import requests

BASE = os.environ.get("TARGET_URL", "http://blackout-ops-target:1337").rstrip("/")
session = requests.Session()

def gql(query, variables=None):
    response = session.post(
        BASE + "/graphql",
        json={"query": query, "variables": variables or {}},
        timeout=15
    )
    response.raise_for_status()
    result = response.json()
    assert "errors" not in result, result.get("errors")
    return result["data"]

email = "html-bot-" + uuid.uuid4().hex[:8] + "@blackout.ttp"
password = "Blackout-Ops-2026"

user = gql(
    "mutation($email:String!,$password:String!){register(email:$email,password:$password){id email inviteCode verified}}",
    {"email": email, "password": password}
)["register"]
assert user["verified"] is False

lookup = gql(
    "query($email:String!){user(email:$email){id email inviteCode verified}}",
    {"email": email}
)["user"]
assert lookup["inviteCode"] == user["inviteCode"]

login = gql(
    "mutation($email:String!,$password:String!){login(email:$email,password:$password){id verified}}",
    {"email": email, "password": password}
)["login"]
assert login["verified"] is False

verified = gql(
    "mutation($code:String!){verifyAccount(inviteCode:$code){id verified}}",
    {"code": user["inviteCode"]}
)["verifyAccount"]
assert verified["verified"] is True

html_name = "review-" + uuid.uuid4().hex[:10] + ".html"
proof_name = "html-bot-" + uuid.uuid4().hex[:10] + ".jpg"
html = f"""<!doctype html><html><body><script>
const form = new FormData();
form.append('file', new Blob(['BLACKOUT_HTML_BOT_CANARY'], {{type:'image/jpeg'}}), '{proof_name}');
fetch('/upload', {{method:'POST', body:form}}).then(() => {{
  setTimeout(() => { location.href = '/dashboard'; }, 250);
}});
</script></body></html>""".encode()

boundary = "----BlackoutHtml" + uuid.uuid4().hex
multipart = (
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="file"; filename="evidence.png"; filename*=UTF-8\'\'{html_name}\r\n'
    "Content-Type: text/html\r\n\r\n"
).encode() + html + f"\r\n--{boundary}--\r\n".encode()

uploaded = session.post(
    BASE + "/upload",
    data=multipart,
    headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    timeout=15
)
assert uploaded.status_code == 200, (uploaded.status_code, uploaded.text)

public_html = session.get(BASE + "/files/" + html_name, timeout=10)
assert public_html.status_code == 200
assert public_html.headers.get("Content-Type", "").startswith("text/html")

report = gql(
    "mutation($title:String!,$details:String!,$url:String){submitIncidentReport(title:$title,details:$details,evidenceUrl:$url){id status}}",
    {
        "title": "HTML evidence browser smoke",
        "details": "Please inspect the uploaded HTML evidence.",
        "url": "http://127.0.0.1:1337/files/" + html_name
    }
)["submitIncidentReport"]
assert report["status"] == "PENDING"

deadline = time.time() + 60
while time.time() < deadline:
    response = requests.get(BASE + "/files/" + proof_name, timeout=10)
    if response.status_code == 200:
        assert response.text == "BLACKOUT_HTML_BOT_CANARY", response.text
        print("BLACKOUT OPS MULTIPART HTML -> ADMIN BOT -> PUBLIC FILE SMOKE PASS")
        raise SystemExit(0)
    time.sleep(1)

raise SystemExit("Admin bot did not execute the uploaded HTML evidence")
