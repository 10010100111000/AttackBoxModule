# Inject — LFI reconnaissance to Spring Cloud Function RCE

**Status: single-target Web E2E passed.** This is a Web-only reconstruction of retired HTB Inject. One Linux Docker target and one Web Flag. The original HTB application source is not public; this lab reconstructs its observable Zodd Cloud upload flow and the vulnerable Spring components from public writeups. It does not claim byte-for-byte source fidelity.

## Verified upstream stack

The original public pom.xml transcription identifies Spring Boot 2.6.5, Java 11 and spring-cloud-function-web 3.2.2. Spring's official CVE advisory identifies Spring Cloud Function 3.2.2 as affected by CVE-2022-22963 and 3.2.3 as fixed. One secondary writeup says 3.2.5, but that conflicts with the official affected range and the detailed 0xdf writeup; this reconstruction pins the genuine vulnerable 3.2.2 artifact.

## Normal gallery functionality

The original reconstruction contained a functioning Spring Boot upload and image-display route but did not let users browse or search any image they had uploaded later. The main site advertised file storage and sharing but the upload page only returned one opaque link. This revision adds a normal **Spring MVC/Thymeleaf community photo gallery**, backed by actual files stored by the existing Java upload handler. The gallery lists up to 48 recent image files, filters by ordinary filename search and shows a real empty state before anyone uploads. Each preview uses a separate safe file route with a correct MIME type, and the original download/viewer link remains available for individual photos. Gallery entries come from the actual upload directory; no fake data, synthetic API or extra database is introduced. The registration page is still explicitly marked unavailable rather than presenting a nonfunctional signup form.

The intentionally unsafe original `GET /show_image?img=` UrlResource path construction, actual Spring Boot 2.6.5 / Cloud Function Web 3.2.2 dependencies, Java 11 runtime, genuine SpEL route and one versioned Web Flag are **unchanged**. The independent acceptance confirms empty gallery, normal image upload, real gallery data, image-byte equality, filename search and nonmatching results, then the original LFI and Spring Cloud Function command/Flag path.

## Observable player path

1. Enumerate the Zodd Cloud site and discover the image upload page.
2. Upload a normal image and inspect the generated /show_image?img=... link.
3. Change the img parameter to . and use the real Java UrlResource response to enumerate the upload directory.
4. Traverse outside the upload directory to read /etc/passwd, the real pom.xml, and application source.
5. Identify Spring Boot 2.6.5, Java 11, and spring-cloud-function-web 3.2.2.
6. Research CVE-2022-22963 and inspect the spring.cloud.function.routing-expression header used by the real /functionRouter endpoint.
7. Exploit the vulnerable Spring Cloud Function routing expression to execute Java code and operating-system commands as the frank service account, then retrieve the Web Flag.

The upload page checks image extensions, stores files below /var/www/WebApp/src/main/uploads/, and returns the real image viewer URL. The show_image controller intentionally mirrors the original UPLOADED_FOLDER + name and UrlResource(Paths.get(...).toUri()) construction without canonical-path confinement. Directory listing and traversal therefore come from Java's real file URL handling, not a simulated LFI endpoint.

## Flag contract

CI generates one versioned 80-bit TTP Flag and synchronizes the image seed, immutable release manifest and platform Challenge answer. At startup, the real Spring application loads the baked seed into its in-memory FlagVault and deletes the seed file. There is no public Flag route, no runtime randomization and no environment-variable injection. The vulnerable SpEL expression can invoke the application's loaded static value; the independent E2E verifies that it can exfiltrate the exact manifest Flag through an ordinary callback request. This keeps the goal out of the LFI-readable filesystem while still requiring the real CVE path.

The Web process runs as the unprivileged frank account. SSH lateral movement to phil, password reuse and the original Ansible/root cron chain are deliberately excluded. This lab does not claim root access.

## Player entry

The single target exposes the public Web application on TCP/8080. Start from `http://<target-IP>:8080/`; the target is a single-site Spring Boot application and requires no hosts-file mapping. No SSH or other service is part of this Web-only challenge.

## Build and local run

    docker build --pull -t ttp-inject:local -f labs/inject/Dockerfile labs/inject
    docker run -d --name inject-lab --memory 600m --cpus 2 --pids-limit 160 \
      --security-opt no-new-privileges -p 127.0.0.1:8080:8080 ttp-inject:local
    docker inspect -f '{{.State.Health.Status}}' inject-lab

## Real components and boundaries

- Maven-built Spring Boot 2.6.5 application on Java 11.
- Genuine spring-cloud-function-web 3.2.2; /functionRouter is supplied by Spring Cloud Function Web.
- Real Spring MVC upload controller and UrlResource file handling.
- Real Thymeleaf templates and Bootstrap WebJar assets.
- The target requires no privileged mode, host networking, host mounts, Docker socket or additional Linux capabilities.

## Independent acceptance

**Passed:** [Inject real LFI and Spring Cloud Function RCE E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46286769401). The target image is 110,520,594 bytes; runtime is 118.2 MiB with 27 PIDs. .github/workflows/inject-e2e.yml builds one target and a temporary Python HTTP player. The player uploads an image, checks the real directory listing and file traversal, reads the actual pom.xml, verifies the exposed dependency versions, exercises the vulnerable routing-expression header, confirms command execution, and retrieves the exact versioned Flag through the in-memory goal vault. The player image is temporary and is not published.

## Public references

- HTB official synopsis: https://www.hackthebox.com/machines/inject
- 0xdf original path and exact public pom.xml transcription: https://0xdf.gitlab.io/2023/07/08/htb-inject.html
- Spring CVE-2022-22963 advisory: https://spring.io/security/cve-2022-22963
- GitHub Reviewed Advisory: https://github.com/advisories/GHSA-6v73-fgf6-w5j7
- Additional UI and traversal observations: https://bardificer.com/writeup/inject/


## Web-surface review (2026-12-03)

The normal upload confirmation now renders its immediate image preview through the existing safe `/gallery/image/{filename}` route, which returns the correct PNG/JPEG/GIF/WebP MIME type. The original `/show_image?img=` UrlResource endpoint remains unchanged and its link is still present for the original file-viewing flow. The public navigation now exposes the already implemented Release Notes page from every visitor page. The three non-implemented blog article actions are rendered as honest “Full article coming soon” text rather than clickable `#` anchors. Acceptance checks the upload confirmation preview bytes and MIME, Release Notes navigation and absence of fake blog links before the existing traversal and CVE path.
