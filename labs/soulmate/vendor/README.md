# CrushFTP vendor dependency (not committed)

CrushFTP is proprietary software. The project deliberately does not store its JARs or ZIP archive in Git.

The selected research-compatible implementation target is **CrushFTP 10.8.0 build 4**. It is in the affected range for CVE-2025-31161 and CVE-2025-54309, but the exact version on the retired HTB machine was not independently identified. This is a deliberate reconstruction choice, not a claim that it is byte-for-byte identical.

## Licensing boundary

The vendor's download page offers a 30-day trial. Its published license grants one license to install and use the software on one computer at a time and states that the software code may not be separately published, distributed, lent, leased, rented or sublicensed. Therefore:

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
