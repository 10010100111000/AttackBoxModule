# CrushFTP 10.8.0 build 4 — Docker image source

The exact historical build is already available as a Docker image. No manual ZIP upload is needed.

## Pinned source

- Docker Hub tag: [netlah/crushftp:10.8.0_4](https://hub.docker.com/r/netlah/crushftp/tags)
- Immutable manifest digest: `sha256:d6eca9c6a3a9d09debde37590ce91b3b1f8bb7587368639cc847487515e67d03`
- Architecture: `linux/amd64`
- Compressed image size reported by Docker Hub: approximately 148.71 MB
- Version metadata inside the image: `/tmp/__version.txt`
- Application archive inside the image: `/tmp/crushftp.zip`
- Runtime base used by the source image: Alpine 3.19 + Eclipse Temurin JRE 17

The image is a third-party Dockerization, not an official CrushFTP-maintained image. Its source repository is [NetLah/docker-crushftp](https://github.com/NetLah/docker-crushftp). The CVE research repository [rufflabs/crushftp_cve-2025-31161](https://github.com/rufflabs/crushftp_cve-2025-31161) independently records the same tag, digest, build date and CrushFTP version.

## Pull and extract without downloading a ZIP manually

```sh
docker pull netlah/crushftp:10.8.0_4

source_container="$(docker create netlah/crushftp:10.8.0_4)"
docker cp "$source_container:/tmp/crushftp.zip" /tmp/CrushFTP10_10.8.0_4.zip
docker cp "$source_container:/tmp/__version.txt" /tmp/crushftp-version.txt
docker rm "$source_container"

grep -Fx "CrushFTP Version = 10.8.0_4" /tmp/crushftp-version.txt
sha256sum /tmp/CrushFTP10_10.8.0_4.zip
```

The GitHub Actions workflow performs these steps automatically, checks the pinned image digest and version metadata, then passes the archive to the Soulmate Docker build through a separate BuildKit named context. The ZIP is not committed to Git and is bind-mounted only for the extraction step, so it is not copied into an intermediate image layer.

## Soulmate integration

The Soulmate image uses its own Ubuntu 22.04 + OpenJDK 17 runtime and extracts the real CrushFTP application into `/opt/crushftp`. It does not inherit the third-party container's startup script, users, exposed ports or configuration. CrushFTP runs under the dedicated unprivileged `crushftp` account, and only the intended HTTP virtual host is routed through Nginx.

The operator has explicitly authorized public GHCR publication of the completed Soulmate image. The release workflow pulls the pinned third-party source image, verifies its immutable digest and CrushFTP build version, extracts the application archive into a temporary BuildKit named context, verifies the archive SHA-256 during the target build, and publishes the final Soulmate image. The source ZIP is not committed to Git or retained as a standalone build artifact.

## Provenance and licensing

The Docker Hub image is third-party and contains proprietary CrushFTP software. The MIT license on the Dockerization repository does not relicense the CrushFTP binary itself. The vendor describes CrushFTP as commercial software and publishes its own license terms.

- [CrushFTP official download page](https://www.crushftp.com/download.html)
- [CrushFTP license](https://www.crushftp.com/license.html)
- [NetLah Docker source](https://github.com/NetLah/docker-crushftp)
- [Rufflabs version and digest provenance](https://github.com/rufflabs/crushftp_cve-2025-31161)
