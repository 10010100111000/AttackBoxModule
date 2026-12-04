# CrushFTP vendor dependency (not committed)

CrushFTP is proprietary software. The project deliberately does not store its JARs or ZIP archive in Git.

The selected research-compatible implementation target is **CrushFTP 10.8.0 build 4**. It is in the affected range for CVE-2025-31161 and CVE-2025-54309, but the exact version on the retired HTB machine was not independently identified. This is a deliberate reconstruction choice, not a claim that it is byte-for-byte identical.

## Licensing boundary

The vendor's download page offers a 30-day trial, says all CrushFTP versions before 10.8.5 are vulnerable, and notes that v10 support ended in March 2026. Its published license grants one license to install and use the software on one computer at a time and states that the software code may not be separately published, distributed, lent, leased, rented or sublicensed. The same clause preserves fair-use exceptions such as permitted library and classroom usage, but it does not expressly resolve a hosted multi-tenant CTF service. Obtain written vendor confirmation before treating that deployment model as covered. Therefore:

- Do not commit the vendor archive or its JARs to this repository.
- Do not publish a GHCR image containing CrushFTP or redistribute such an image to learners without written permission from CrushFTP.
- A core-only CI pass is not full Soulmate acceptance.
- Before a persistent hosted deployment, obtain an appropriate CrushFTP license and confirm with the vendor that the intended single-host, multi-user training-service use is permitted.

Official references:
- Download and 30-day trial: https://www.crushftp.com/download.html
- License agreement: https://www.crushftp.com/license.html
- CrushFTP 10 Linux installation and admin creation: https://www.crushftp.com/crush10wiki/Wiki.jsp?page=Linux%20Install
- CrushFTP 10 Admin API / CrushTunnel: https://www.crushftp.com/wiki/CrushFTP10/API

## Local engineering build

Obtain an authorized CrushFTP 10.8.0 build 4 archive from a source you are legally entitled to use. Keep it outside Git and provide it as a BuildKit secret:

    docker buildx build \
      --secret id=crushftp_archive,src=/secure/path/CrushFTP10_10.8.0_4.zip \
      --build-arg CRUSHFTP_SHA256="$(sha256sum /secure/path/CrushFTP10_10.8.0_4.zip | cut -d' ' -f1)" \
      --build-arg CRUSHFTP_REQUIRED=1 \
      -t ttp-soulmate:local -f labs/soulmate/Dockerfile labs/soulmate

The Dockerfile verifies the supplied archive's SHA-256 and never reads a vendor binary from Git. A local engineering build is not authorization to publish the resulting image.


## Historical build verification (2026-12)

The vendor's official [CrushFTP v10 build history](https://www.crushftp.net/version10_build.html) lists **10.8.0 build 4** and describes that build's SMB3 library update. The same official history lists the 10.8.4 line's unauthenticated HTTP(S) login fix; the official [download page](https://www.crushftp.com/download.html) currently advertises CrushFTP 11 and links to an older-v10 download without exposing a selectable historical 10.8.0_4 archive. The selected 10.8.0_4 target is therefore a research-compatible vulnerable build, not a vendor-confirmed copy of the retired HTB instance.

A third-party security-research repository advertises a 10.8.0_4 archive, but it is not a vendor distribution channel and does not establish permission to redistribute CrushFTP. It is not treated as an approved build input. Obtain the historical archive from a source the operator is entitled to use and get written vendor confirmation for the intended hosted training use before full-image publication.
