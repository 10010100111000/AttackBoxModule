#!/usr/bin/env python3
import json
import re
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
manifest = json.loads((LAB / "flags/releases/0.1.0.json").read_text(encoding="utf-8"))
flag = (LAB / "flags/web.txt").read_text(encoding="utf-8").strip()
package = json.loads((LAB / "package.json").read_text(encoding="utf-8"))

assert manifest["version"] == "0.1.0"
assert manifest["format"] == "TTP{16-lowercase-base32}"
assert manifest["flag"] == flag
challenge = LAB.parents[1] / "challenges/speednet/SpeedNet.md"
challenge_text = challenge.read_text(encoding="utf-8")
assert "category: Web Security" in challenge_text
assert "lab: speednet" in challenge_text
assert "  - IDOR" in challenge_text
assert 'answer: "' + flag + '"' in challenge_text
assert re.fullmatch(r"TTP\{[a-z2-7]{16}\}", flag)

expected = {
    "@apollo/server": "6.0.1",
    "@as-integrations/express5": "2.0.0",
    "bcryptjs": "3.0.3",
    "better-sqlite3": "13.2.0",
    "express": "5.3.0",
    "graphql": "17.1.0",
    "jsonwebtoken": "9.0.3",
    "typescript": "7.1.2",
    "vite": "8.4.6",
}
for name, version in expected.items():
    actual = package["dependencies"].get(name) or package["devDependencies"].get(name)
    assert actual == version, (name, actual, version)

for path in (LAB / "src/client").rglob("*"):
    if path.is_file():
        assert flag not in path.read_text(encoding="utf-8"), str(path)

dockerfile = (LAB / "Dockerfile").read_text(encoding="utf-8")
assert "node:26.15.1-bookworm-slim" in dockerfile
assert "FROM nginx:1.28.0-bookworm AS runtime" in dockerfile
assert "flags/web.txt" in dockerfile
nginx_conf = (LAB / "nginx.conf").read_text(encoding="utf-8")
assert "proxy_set_header Host $http_host;" in nginx_conf
app_source = (LAB / "server/app.js").read_text(encoding="utf-8")
schema_source = (LAB / "server/schema.js").read_text(encoding="utf-8")
database_source = (LAB / "server/database.js").read_text(encoding="utf-8")
assert "allowBatchedHttpRequests: true" in app_source
assert "userProfile(userId: Int!)" in schema_source
assert "dataUsage: Float!" in schema_source
assert "enum Plan { BASIC PREMIUM BUSINESS }" in schema_source
assert "devForgotPassword(email: String!)" in schema_source
assert "login(email: String!, password: String!): AuthPayload'" in schema_source
assert "verifyTwoFactor(token: String!, otp: String!): AuthPayload'" in schema_source
assert "UNAUTHENTICATED" in schema_source
assert "X-Powered-By" not in app_source
assert "app.disable('x-powered-by')" not in app_source
assert "two_factor_sessions" in database_source
assert "invoice_number" in database_source
print("SpeedNet release manifest, seed and dependency pins are consistent.")
