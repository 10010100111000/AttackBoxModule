# CrushFTP vendor dependency (not committed)

CrushFTP is proprietary software. The project deliberately does not store its JARs or ZIP archive in Git.

For local engineering tests, obtain an authorized CrushFTP 10.8.x archive from the vendor or another source you are legally entitled to use. The selected research-compatible version is **10.8.0 build 4**; it is within the affected range for CVE-2025-31161. The exact version of the retired HTB image was not independently identified, so this is a deliberate reconstruction choice, not a claim that it is byte-for-byte identical.

Place the archive outside Git and provide it as a BuildKit secret:

    docker buildx build \
      --secret id=crushftp_archive,src=/secure/path/CrushFTP10_10.8.0_4.zip \
      --build-arg CRUSHFTP_SHA256="$(sha256sum /secure/path/CrushFTP10_10.8.0_4.zip | cut -d' ' -f1)" \
      --build-arg CRUSHFTP_REQUIRED=1 \
      -t ttp-soulmate:local -f labs/soulmate/Dockerfile labs/soulmate

Do not publish an image containing CrushFTP to GHCR or distribute it to learners until the required licensing/redistribution permission has been confirmed. The normal CI core build intentionally omits this proprietary dependency and is **not** a full Soulmate target.
