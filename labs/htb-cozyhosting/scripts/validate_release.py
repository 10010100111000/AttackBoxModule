#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FLAG_RE = re.compile(r"^TTP\{[a-z2-7]{16}\}$")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", default="0.1.0")
    args = parser.parse_args()

    manifest_path = ROOT / "flags" / "releases" / f"{args.version}.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1 or manifest.get("lab") != "htb-cozyhosting":
        raise SystemExit("invalid CozyHosting release manifest identity")
    if manifest.get("version") != args.version:
        raise SystemExit("manifest version does not match requested version")

    flags = manifest.get("flags", {})
    if set(flags) != {"web", "user", "root"}:
        raise SystemExit("CozyHosting 0.1.0 requires exactly Web, User and Root flags")
    values = list(flags.values())
    if len(set(values)) != 3 or not all(FLAG_RE.fullmatch(value) for value in values):
        raise SystemExit("flags must be unique TTP{16-lowercase-base32} values")

    for stage in ("user", "root"):
        actual = (ROOT / "flags" / f"{stage}.txt").read_text(encoding="utf-8").strip()
        if actual != flags[stage]:
            raise SystemExit(f"{stage} flag file does not match the release manifest")

    seed = (ROOT / "scripts" / "seed.sql").read_text(encoding="utf-8")
    if flags["web"] not in seed:
        raise SystemExit("Web Flag is missing from the protected maintenance note")
    if "CREATE TYPE role AS ENUM ('User', 'Admin')" not in seed:
        raise SystemExit("users.role must use the original PostgreSQL role enum")
    if "REFERENCES users(name)" not in seed:
        raise SystemExit("hosts.username must reference users.name")
    if "'localhost'," not in seed or "'kanderson'," not in seed:
        raise SystemExit("the seeded maintenance record must use original form defaults")

    repo = ROOT.parents[1]
    expected_challenges = {
        "challenges/cozyhosting-web/云端主机管理控制台.md": ["web"],
        "challenges/cozyhosting-user/维护服务账户.md": ["web", "user"],
        "challenges/cozyhosting-root/远程维护权限.md": ["web", "user", "root"],
    }
    for relative, stages in expected_challenges.items():
        challenge = repo / relative
        content = challenge.read_text(encoding="utf-8")
        for stage in stages:
            if flags[stage] not in content:
                raise SystemExit(f"{relative} is missing the {stage} flag answer")

    properties = (ROOT / "src/main/resources/application.properties").read_text(encoding="utf-8")
    for required in (
        "server.address=127.0.0.1",
        "server.servlet.session.timeout=5m",
        "management.endpoints.web.exposure.include=health,beans,env,sessions,mappings",
        "spring.datasource.url=jdbc:postgresql://localhost:5432/cozyhosting",
        "spring.datasource.password=Vg&nvzAQ7XxR",
    ):
        if required not in properties:
            raise SystemExit(f"application.properties is missing required original behavior: {required}")

    app_source = (ROOT / "src/main/java/htb/cloudhosting/CozyHostingApp.java").read_text(encoding="utf-8")
    for required in (
        '@Endpoint(id = "sessions")',
        "SessionsEndpointAutoConfiguration",
        "SELECT SESSION_ID, PRINCIPAL_NAME FROM SPRING_SESSION",
        '"UNAUTHORIZED"',
    ):
        if required not in app_source:
            raise SystemExit(f"original-compatible Sessions endpoint is missing required behavior: {required}")

    if 'addViewController("/addhost")' not in app_source:
        raise SystemExit("the original /addhost view mapping is missing")
    if (ROOT / "src/main/resources/templates/addhost.html").exists():
        raise SystemExit("do not invent an Add Host page: the original JAR contains only index, login and admin templates")
    if '@PostMapping("/addhost")' in app_source:
        raise SystemExit("/addhost is not a host-registration API; maintenance is handled by /executessh")
    if '@GetMapping("/logout")' not in app_source or 'session.invalidate()' not in app_source:
        raise SystemExit("GET /logout must invalidate the current session")
    if "ResponseEntity.noContent().build()" not in app_source:
        raise SystemExit("GET /logout must preserve the original HTTP 204 response")

    homepage = (ROOT / "src/main/resources/templates/index.html").read_text(encoding="utf-8")
    for required in (
        "What do you get out of the box",
        "All admin tools you'll ever need",
        "Easy scaling",
        "Reporting tools",
        "Free Plan",
        "Starter Plan",
        "Business Plan",
        "Ultimate Plan",
        "Up to 4 hosts",
        "Up to 20 hosts",
    ):
        if required not in homepage:
            raise SystemExit(f"original Cozy Hosting homepage content is missing: {required}")

    dashboard = (ROOT / "src/main/resources/templates/admin.html").read_text(encoding="utf-8")
    for required in ('id="trafficChart"', "Keep your hosts patched!", 'action="/executessh"', "maintenanceNote"):
        if required not in dashboard:
            raise SystemExit(f"original Cozy Cloud dashboard behavior is missing: {required}")
    if not (ROOT / "src/main/resources/static/assets/vendor/echarts/echarts.min.js").is_file():
        raise SystemExit("the original Running software ECharts dependency is missing")
    for asset in (
        "favicon.png", "logo.png", "hero-bg.png", "hero-img.png", "footer-bg.png",
        "profile-img.jpg", "values-1.png", "values-2.png", "values-3.png",
        "pricing-free.png", "pricing-starter.png", "pricing-business.png", "pricing-ultimate.png",
    ):
        if not (ROOT / "src/main/resources/static/assets/img" / asset).is_file():
            raise SystemExit(f"original Cozy Hosting image asset is missing: {asset}")
    if 'class="admin-footer"' not in dashboard or 'class="back-to-top"' not in dashboard:
        raise SystemExit("the Cozy Cloud dashboard footer or back-to-top control is missing")
    if not (ROOT / "src/main/resources/static/js/cozy-ui.js").is_file():
        raise SystemExit("the shared back-to-top interaction script is missing")
    if 'class="back-to-top"' not in homepage:
        raise SystemExit("the Cozy Hosting homepage back-to-top control is missing")

    login = (ROOT / "src/main/resources/templates/login.html").read_text(encoding="utf-8")
    if 'name="remember"' not in login:
        raise SystemExit("the original Remember me form control is missing")

    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    if "--uid 1003 --gid 1003" not in dockerfile:
        raise SystemExit("josh must retain the original UID/GID 1003")
    if "EXPOSE 5432" in dockerfile or "EXPOSE 8080" in dockerfile:
        raise SystemExit("PostgreSQL and the Spring Boot backend must remain loopback-only")
    if "manchesterunited" in dockerfile:
        raise SystemExit("plaintext SSH training password must not appear in target image build instructions")
    if "manchesterunited" in seed:
        raise SystemExit("plaintext training password must not appear in the database seed")

    print("PASS: CozyHosting 0.1.0 flags, locations, challenge accumulation and source constraints match.")


if __name__ == "__main__":
    main()
