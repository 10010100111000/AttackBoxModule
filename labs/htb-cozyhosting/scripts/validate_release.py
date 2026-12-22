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
        raise SystemExit("Web Flag is missing from the protected host maintenance record")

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

    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    if "EXPOSE 5432" in dockerfile or "EXPOSE 8080" in dockerfile:
        raise SystemExit("PostgreSQL and the Spring Boot backend must remain loopback-only")
    if "manchesterunited" in dockerfile:
        raise SystemExit("plaintext SSH training password must not appear in target image build instructions")
    if "manchesterunited" in seed:
        raise SystemExit("plaintext training password must not appear in the database seed")

    print("PASS: CozyHosting 0.1.0 flags, locations, challenge accumulation and source constraints match.")


if __name__ == "__main__":
    main()
