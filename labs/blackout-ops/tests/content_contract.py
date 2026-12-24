#!/usr/bin/env python3
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[3]
LAB=ROOT/"labs/blackout-ops"
FLAG="TTP{n4v7c2p5x6m3r7ta}"
def require(ok,msg):
    if not ok: raise SystemExit("Blackout Ops contract failed: "+msg)
def read(path): return (ROOT/path).read_text(encoding="utf-8")
def main():
    manifest=json.loads((LAB/"flags/releases/0.1.0.json").read_text())
    require(manifest["flag"]==FLAG,"release manifest")
    require((LAB/"flags/web.txt").read_text().strip()==FLAG,"baked Flag")
    package=json.loads((LAB/"package.json").read_text())
    require(package["dependencies"]["busboy"]=="1.6.0","Busboy version")
    require(package["dependencies"]["graphql"]=="15.8.0","GraphQL version")
    docker=read("labs/blackout-ops/Dockerfile")
    for needle in ("openresty","lua-resty-multipart-parser","COPY flags/web.txt","chmod 0440 /opt/blackout/flags/web.txt","EXPOSE 80"):
        require(needle in docker,"Dockerfile missing "+needle)
    parser=read("labs/blackout-ops/vendor/lua-resty-multipart-parser/lib/resty/multipart/parser.lua")
    require('filename\\s*=' in parser and 'filename\\*' not in parser,"Lua parser should inspect ordinary filename only")
    routes=read("labs/blackout-ops/routes/pages.js")
    require("Busboy" in routes and "info.filename" in routes and "express.static(UPLOAD" in routes,"real upload storage and file serving")
    resolvers=read("labs/blackout-ops/graphql/resolvers.js")
    require("inviteCode" in resolvers and "submitIncidentReport" in resolvers and "visitReport" in resolvers,"GraphQL and administrator review")
    admin=read("labs/blackout-ops/views/admin.ejs")
    require("admin-flag" in admin and "incidentReports" in admin and "container.innerHTML" in admin,"administrator Flag and report rendering")
    bot=read("labs/blackout-ops/bot.js")
    require("puppeteer.launch" in bot and "page.goto(target.href" in bot,"real administrator browser")
    challenge=read("challenges/blackout-ops/Blackout Ops.md")
    require(FLAG in challenge and "File Upload" in challenge and "XSS" in challenge,"Challenge metadata and Flag")
    print("Blackout Ops static content contract: PASS")
if __name__=="__main__": main()
