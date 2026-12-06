#!/usr/bin/env python3
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
LAB=ROOT/"labs/campus-orientation"
manifest=json.loads((LAB/"flags/releases/0.3.0.json").read_text())
flags=manifest["flags"]
assert list(flags)==["default_credentials","phone_binding_takeover"]
assert all(re.fullmatch(r"TTP\{[a-z2-7]{16}\}",v) for v in flags.values())
app=(LAB/"src/app.js").read_text()
db=(LAB/"src/db.js").read_text()
challenge1=(ROOT/"challenges/campus-orientation-default-credentials/新生初始凭据.md").read_text()
challenge2=(ROOT/"challenges/campus-orientation-phone-binding/手机验证身份绑定.md").read_text()
for key,body in [("default_credentials",challenge1),("phone_binding_takeover",challenge2)]:
    answers=re.findall(r'(?m)^answer: "([^"]+)"$',body)
    assert answers==[flags[key]], key+" Challenge answer differs from release manifest"
    assert db.count(flags[key])==1, key+" Flag must appear in one seeded student message"

assert "20261234567892" in db and "'567892','active'" in db
assert "20261234567893" in db and "randomBytes(32).toString('base64url')" in db
start=app.index("app.post('/portal/phone-change/complete'")
end=app.index("app.get('/staff'",start)
phone_change=app[start:end]
assert "req.session.mobileVerified" in phone_change
assert "req.session.verifiedPhone!==phone" in phone_change
assert "UPDATE students SET phone=? WHERE account_id=?" in phone_change
assert "req.session.verifiedAccountId" not in phone_change
assert "app.post('/forgot-password/complete'" in app
assert "orientation-password-reset" in app

app=(LAB/"src/app.js").read_text()
sms=(LAB/"src/sms.js").read_text()
phone_start=app.index("app.post('/portal/phone-change/complete'")
phone_end=app.index("app.get('/staff'",phone_start)
phone_handler=app[phone_start:phone_end]
assert "req.session.mobileVerified" in phone_handler
assert "req.session.verifiedPhone!==phone" in phone_handler
assert "orientation-phone-change" in phone_handler
assert "UPDATE students SET phone=? WHERE account_id=?" in phone_handler
assert "req.session.verifiedAccountId" not in phone_handler
assert "app.post('/forgot-password/complete'" in app
assert "orientation-password-reset" in app
assert "getTestInboxForSession(req.user.id,req.session.tokenHash)" in app
assert "WHERE account_id=? AND session_hash=?" in sms

print("Campus Orientation 0.3.0: both Flag mappings, seeded identities, phone-change state and recovery routes verified.")
