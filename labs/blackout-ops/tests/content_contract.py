#!/usr/bin/env python3
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[3]
LAB = ROOT / "labs/blackout-ops"
FLAG = "TTP{n4v7c2p5x6m3r7ta}"

def require(ok, message):
    if not ok:
        raise SystemExit("Blackout Ops contract failed: " + message)

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

def main():
    manifest = json.loads((LAB / "flags/releases/0.1.0.json").read_text())
    require(manifest["flag"] == FLAG, "release manifest")
    require((LAB / "flags/web.txt").read_text().strip() == FLAG, "baked Flag")

    package = json.loads((LAB / "package.json").read_text())
    require(package["dependencies"]["busboy"] == "0.3.1", "legacy Busboy version")
    require(package["dependencies"]["@apollo/server"] == "4.12.2", "Apollo Server version")
    require(package["dependencies"]["nunjucks"] == "3.2.4", "Nunjucks version")

    docker = read("labs/blackout-ops/Dockerfile")
    for needle in ("openresty", "lua-resty-multipart-parser", "COPY flags/web.txt /flag.txt",
                   "FLAG_PATH=/flag.txt", "EXPOSE 1337"):
        require(needle in docker, "Dockerfile missing " + needle)

    require("Puppeteer browser binary missing" in docker and "p.executablePath()" in docker and
            "runuser -u blackout-web" in docker and "HOME=/home/blackout-web" in docker and
            "PATH=/usr/local/bin:/usr/bin:/bin" in docker and "http_proxy=http://127.0.0.1:9999" in docker and
            "https_proxy=http://127.0.0.1:9999" in docker and
            "HTTP_PROXY=http://127.0.0.1:9999" in docker and
            "HTTPS_PROXY=http://127.0.0.1:9999" in docker and
            "no_proxy=127.0.0.1,localhost" in docker and
            "NO_PROXY=127.0.0.1,localhost" in docker and "--proxy-server=http://127.0.0.1:9999" in docker and
            "--proxy-bypass-list=127.0.0.1;localhost" in docker and "p.launch(" in docker and "browser.close()" in docker,
            "Docker build must verify downloaded browser binary")

    parser = read("labs/blackout-ops/vendor/lua-resty-multipart-parser/lib/resty/multipart/parser.lua")
    require("filename" in parser and "parse_part" in parser, "upstream Lua parser filename matcher")

    guard = read("labs/blackout-ops/config/upload-guard.lua")
    require("local allowed_extensions = { \"jpg\", \"png\", \"gif\" }" in guard and
            "if filename then" in guard and "ngx.req.set_body_data(body)" in guard,
            "Lua validator must preserve the exact LAC allow-list, nil-filename and body-forwarding behavior")

    routes = read("labs/blackout-ops/routes/pages.js")
    require("new Busboy(" in routes and "bb.on('file'" in routes,
            "legacy Busboy API")
    require("path.join(UPLOAD_DIR, filename)" in routes and "INSERT INTO uploads(filename,size,uploadDate,uploadedBy)" in routes,
            "original upload storage and metadata shape")
    require("express.static(UPLOAD_DIR" in routes, "public uploaded-file serving")

    app = read("labs/blackout-ops/app.js")
    require("introspection: true" in app, "GraphQL introspection must remain enabled")
    require("app.listen(PORT, '127.0.0.1'" in app, "Node must bind to loopback")

    schema = read("labs/blackout-ops/graphql/schema.js")
    require("type Upload { id: ID! filename: String! size: Int! uploadDate: String! uploadedBy: ID! }" in schema and
            "uploads: [Upload!]!" in schema,
            "GraphQL upload metadata schema")

    resolvers = read("labs/blackout-ops/graphql/resolvers.js")
    require("inviteCode" in resolvers and "user:" in resolvers and "submitIncidentReport" in resolvers and "visitReport" in resolvers,
            "GraphQL invite-code disclosure and admin reviewer")
    require("SELECT id,filename,size,uploadDate,uploadedBy FROM uploads" in resolvers,
            "upload metadata query")
    require("target.startsWith('http://')" in resolvers and "target.startsWith('https://')" in resolvers,
            "source-compatible evidence URL prefix check")

    entrypoint = read("labs/blackout-ops/scripts/entrypoint.sh")
    require("FLAG_PATH=/flag.txt" in entrypoint and "/opt/blackout/flags/web.txt" not in entrypoint and
            "HOME=/home/blackout-web" in entrypoint and "PATH=/usr/local/bin:/usr/bin:/bin" in entrypoint and
            "http_proxy=http://127.0.0.1:9999" in entrypoint and
            "https_proxy=http://127.0.0.1:9999" in entrypoint and
            "HTTP_PROXY=http://127.0.0.1:9999" in entrypoint and
            "HTTPS_PROXY=http://127.0.0.1:9999" in entrypoint and
            "no_proxy=127.0.0.1,localhost" in entrypoint and "NO_PROXY=127.0.0.1,localhost" in entrypoint,
            "runtime Flag path and non-root process environment must match Dockerfile")

    proxy = read("labs/blackout-ops/config/openresty.conf")
    require("listen 1337" in proxy and "proxy_pass http://127.0.0.1:3000" in proxy and
            "location ~* ^/upload/?$" in proxy,
            "OpenResty and Node ports plus normalized upload-route aliases must match")

    bot = read("labs/blackout-ops/bot.js")
    require("127.0.0.1:1337" in bot and "waitForNavigation" in bot and
            "puppeteer.launch" in bot and "page.goto(target.href" in bot and
            "--proxy-server=http://127.0.0.1:9999" in bot and
            "--proxy-bypass-list=127.0.0.1;localhost" in bot,
            "admin bot origin, browser launch and navigation contract")

    healthcheck = read("labs/blackout-ops/healthcheck.js")
    require("check(3000)" in healthcheck and "check(1337)" in healthcheck,
            "health check must cover both Node and OpenResty")

    seed = read("labs/blackout-ops/seed.js")
    require("crypto.randomBytes(32)" in seed and "adminEmail" in seed,
            "random administrator password generation")

    evidence = read("labs/blackout-ops/public/evidence.html")
    require('accept=".jpg,.png,.gif,image/jpeg,image/png,image/gif"' in evidence and
            "Accepted formats are JPG, PNG and GIF." in evidence,
            "evidence UI must match the upstream Lua allow-list")

    admin = read("labs/blackout-ops/views/admin.html")
    require("{{ flag }}" in admin and "reports-container" in admin and "container.innerHTML" in admin,
            "Nunjucks admin template and client-side report rendering")

    challenge = read("challenges/blackout-ops/Blackout Ops.md")
    require(FLAG in challenge and "  - Web\n" in challenge and "File Upload" in challenge and "XSS" in challenge,
            "Challenge metadata and Flag")

    smoke = read("labs/blackout-ops/tests/parser_diff_smoke.py")
    require("user(email" in smoke and "query{me" in smoke and "before-verification.jpg" in smoke and "allow_redirects=False" in smoke and "incidentReports{id title}" in smoke and "filename*=" in smoke and
            "duplicate-" in smoke and "filename=" in smoke and 'filename=""' in smoke and '("/upload/", "/UPLOAD")' in smoke and "query{uploads" in smoke and
            "uploadDate" in smoke and '("jpg", "png", "gif")' in smoke and '".jpeg"' in smoke,
            "GraphQL, multipart differential, upload metadata and exact LAC allow-list smoke")

    html_smoke = read("labs/blackout-ops/tests/html_bot_smoke.py")
    require('a="hoge.png"' in html_smoke and '"filename=' in html_smoke and "BLACKOUT_HTML_BOT_CANARY" in html_smoke and "filename*=" in html_smoke and "BLACKOUT_SVG_BOT_CANARY" in html_smoke and "EXPECTED_FLAG" in html_smoke and
            "OFFICIAL SVG -> ADMIN BOT -> EXACT WEB FLAG E2E PASS" in html_smoke and "location.href = '/dashboard'" in html_smoke,
            "multipart HTML upload and admin browser execution smoke")

    egress_smoke = read("labs/blackout-ops/tests/egress_policy_smoke.py")
    require("http://attacker.test:" in egress_smoke and "socket.gethostbyname" in egress_smoke and "is_loopback" in egress_smoke and "socket.create_connection" in egress_smoke and "received.wait(18)" in egress_smoke and
            "ADMIN BROWSER EGRESS BLOCK PASS" in egress_smoke,
            "non-loopback admin browser egress smoke")

    admin_smoke = read("labs/blackout-ops/tests/admin_bot_smoke.py")
    require("EXPECTED_FLAG" in admin_smoke and "querySelector('h4')" in admin_smoke and "setTimeout" in admin_smoke and "FULL WEB FLAG E2E PASS" in admin_smoke,
            "end-to-end admin browser stored-XSS smoke")

    attacker = read("labs/blackout-ops/tests/Dockerfile.attacker")
    require("py_compile" in attacker and "parser_diff_smoke.py" in attacker and
            "html_bot_smoke.py" in attacker and "egress_policy_smoke.py" in attacker and "admin_bot_smoke.py" in attacker,
            "attacker image must compile and run all player smoke tests")

    runner = read("labs/blackout-ops/tests/run_local_acceptance.sh")
    require("content_contract.py" in runner and "docker build" in runner and
            "trap cleanup EXIT" in runner and "--network-alias attacker.test" in runner and
            "ttp-blackout-ops-attacker:local" in runner,
            "one-command local Docker acceptance runner")

    print("Blackout Ops static content contract: PASS")

if __name__ == "__main__":
    main()
