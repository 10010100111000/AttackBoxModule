# Strutted — single-container HTB reproduction

**Status:** Merged to main via PR #213 and published to GHCR. Main commit: `3a48bd43a351`.

## Reference and fidelity

- Original: [HTB Strutted](https://www.hackthebox.com/machines/strutted), Linux / Medium, released 2025-01-23.
- Technical reference: [0xdf — HTB Strutted](https://0xdf.gitlab.io/2025/01/28/htb-strutted.html).
- Security advisory: [Apache Struts S2-067 / CVE-2024-53677](https://cwiki.apache.org/confluence/display/WW/S2-067).
- The original downloadable application bundle is described in public writeups. This Lab does not redistribute that bundle or copy its custom source. The image-hosting business is independently implemented for TryToPwn.
- The vulnerable component is the real Apache Struts 6.3.0.1 release and its legacy `FileUploadInterceptor`. The upload action uses the actual Struts interceptor/parameter-binding path and file persistence; it is not a fake API or payload-string simulator.
- The application uses real SQLite persistence for image-to-share-link mappings and Web Flag storage, real Tomcat/JSP execution, Ubuntu OpenSSH, Nginx and tcpdump.

## Topology

One Ubuntu 22.04 target container:
- TCP/80: Nginx reverse proxy to loopback Tomcat 9.0 and Struts 6.3.0.1 WAR.
- TCP/22: OpenSSH for james.
- Local SQLite database for share-link metadata and the Web Flag.
- Tomcat 8080 and SQLite are not published. Only HTTP and SSH are exposed.
- No second target container, Docker socket, host access or container escape is part of the Lab.
- Nginx listens as `default_server`; the supported initial entry is `http://<靶机IP>:80/`. No `strutted.trytopwn.test` hosts mapping is required.

## Learning stages and Flags

One Lab, three independent Challenge definitions, one immutable image release, three distinct Flags:

1. **Web service account — Web Flag (additional TryToPwn stage):** exploit the genuine Struts file-upload parameter-binding flaw to execute as Tomcat; retrieve the Web Flag from the application's SQLite `APP_CONFIG` table. The database directory is accessible to Tomcat but not to james.
2. **James — User Flag:** inspect the real Tomcat configuration exposed by the Web foothold, identify the credential reused by the `james` SSH account, log in over OpenSSH and retrieve the User Flag.
3. **Root — Root Flag:** start again from the public HTTP entry, independently complete the required foothold and SSH credential discovery, then audit sudo and the real tcpdump post-rotation helper boundary.

Challenge Flag mapping is cumulative, matching the progressive assessment contract:

- **Strutted Web:** Web Flag.
- **SSH Foothold (User):** Web Flag + User Flag.
- **Strutted Linux (Root):** Web Flag + User Flag + Root Flag.

Each Challenge starts from a fresh target at the public HTTP IP:80 entry and independently performs every preceding stage needed to reach its own objective. No Challenge depends on another Challenge's completion record, session or previously submitted Flag. The Web Flag is an additional TryToPwn learning stage, not an assertion about the original HTB scoring objectives.

## Normal business acceptance

| Visible operation | Route | Expected behavior | Verification |
|---|---|---|---|
| Home / uploader | `/` | Render upload form and format/size guidance | Passed baseline CI |
| Image upload | `POST /upload.action` | Validate image content type and magic bytes; persist file and metadata | Passed baseline CI |
| Share link | `/s/{id}` | Resolve an existing short ID from SQLite and render the image | Passed baseline CI |
| Direct image | `/uploads/{timestamp}/{name}` | Serve uploaded image bytes | Passed baseline CI |
| How it works | `/how` | Explain the ordinary upload/share flow | Passed baseline CI |
| About us | `/about` | Present service information | Passed baseline CI |
| Project bundle | `/download.action` | Return a real ZIP containing the Maven source/build context | Passed baseline CI |
| Invalid upload / unknown share | Upload form / `/s/{id}` | Show useful errors; unknown share returns 404 | Passed baseline CI |

The copy-link control includes an HTTP-compatible fallback. No third-party CDN is required for the site's primary pages.

## Independent desktop browser review

`.github/workflows/strutted-frontend-review.yml` builds the same single-container target and runs a separate Chromium browser at a 1440×1000 desktop viewport. It covers the public uploader, invalid/valid image validation, generated share link, image preview/direct retrieval, unknown-share feedback, How/About pages and the downloadable project ZIP. It uses only a synthetic image and does not execute the Struts vulnerability payload or retrieve Flags. Screenshots and a check report are uploaded as a workflow artifact.

## Runtime identities and permissions

| Identity | Purpose | Expected boundary |
|---|---|---|
| `tomcat` | Runs the real Struts application | Can read the Web Flag database and Tomcat configuration; cannot read James or Root Flags |
| `james` | SSH user | Can read User Flag and run the configured tcpdump sudo command; cannot read the Web database or Root Flag |
| `root` | System administrator | Can read Root Flag |

The live Tomcat configuration intentionally retains the commented sample administrator credential reused by the james SSH account. The sample configuration distributed from `/download.action` is not the live configuration. The runtime normalizes tcpdump to `/usr/sbin/tcpdump` so the sudo rule retains the original command path. Tomcat is started with `no_new_privs` to keep Web RCE within the application-service privilege boundary.

## Exact component versions from baseline CI

| Component | Version |
|---|---|
| Apache Struts | 6.3.0.1 |
| Apache Tomcat | 9.0.58-1ubuntu0.2 |
| OpenJDK | 17.0.21.1+2-1~22.04.1 |
| Nginx | 1.18.0-6ubuntu14.25 |
| OpenSSH | 1:8.9p1-3ubuntu0.18 |
| tcpdump | 4.99.1-3ubuntu0.2 |

These package versions are pinned in the Dockerfile. Struts 6.3.0.1 remains the intentionally vulnerable upstream dependency required for the isolated lab.

## Verification evidence

**Final PR target-specific CI #47365660283** passed:
- Immutable Flag manifest, image seeds and Challenge Quiz answers match.
- Multi-stage image build and one-container startup; Nginx, Tomcat, SSH daemon and application routes healthy.
- SSH port reachable; password authentication as `james` succeeds and returns the exact User Flag.
- Real image upload, SQLite share-link persistence, share page and direct image retrieval.
- Invalid image rejection, unknown share 404 and project ZIP download.
- Harmless JSP uploaded through the real Struts 6.3.0.1 legacy interceptor; the JSP executed as `tomcat` and queried the actual SQLite `APP_CONFIG.web_flag` value (CVE-2024-53677 mechanism).
- The JSP-returned Web Flag exactly matches the immutable release manifest; `james` cannot read the database.
- User and Root Flag locations and permissions match the manifest; Tomcat cannot read the User Flag; james cannot read the Root Flag.
- Tomcat has `NoNewPrivs=1`; james has the real sudo tcpdump command.
- tcpdump post-rotation helper executed with effective UID 0 and verified that `/root/root.txt` is readable.
- Container restart and health recovery.

Measured image size: **192,968,109 bytes**. Memory after restart: **168.3 MiB**; PIDs: **50**.

## Published image

- Latest: `ghcr.io/10010100111000/attackbox-labs:strutted-latest`
- Immutable: `ghcr.io/10010100111000/attackbox-labs:strutted-sha-3a48bd43a351`
- Digest: `sha256:a43e3c073ab3c51f544a16e183c97c0490c6687ba49eaf42a209841f090c0a60`
- Publication CI: [#47366366140](https://github.com/10010100111000/AttackBoxModule/actions/runs/47366366140)

The main publication workflow successfully built and pushed both tags. Its separate startup/health step is skipped by that workflow; the PR acceptance CI above independently passed startup, health, restart, and all target-specific stage checks.

**Current audit-branch full-chain acceptance passed:** Strutted Lab Run #177 (`49675024802`) completed one uninterrupted player session from public HTTP: genuine Struts upload (CVE-2024-53677) → Tomcat execution and exact Web Flag → live Tomcat configuration credential discovery → OpenSSH `james` and exact User Flag → sudo tcpdump post-rotation helper → UID 0 and exact Root Flag. The workflow also verified Flag locations/permissions, helper identity, immutable Manifest values, and a successful container restart with healthy recovery. The Jammy runtime uses snapshot `20261214T180000Z` with the matching nginx `.25` package set. Runtime measurement: image 192,970,341 bytes; memory 181.5 MiB; 47 PIDs.

## Reproduction constraints and differences

- The custom Strutted application is independently implemented from public behavior and evidence; it is not claimed to be the original HTB source.
- The app keeps the observed home, How, About, upload, share and downloadable project-bundle workflows. The original clipboard behavior is improved for non-secure HTTP contexts.
- The Root stage depends on the normal Docker `NET_RAW` capability for packet capture; no privileged mode is required.
- Jammy runtime packages are resolved from Ubuntu archive snapshot `20261214T180000Z`, immediately after the `nginx 1.18.0-6ubuntu14.25` security publication. The target pins `.25` so the nginx metapackage and its `nginx-core`/`nginx-light` alternatives resolve from one coherent archive state; the remaining runtime package versions are pinned to that same snapshot.
- The audit-branch acceptance requires both the uninterrupted Web RCE → credential discovery → SSH → Root player chain and three separate clean-target Challenge runs. The separate runs assert the cumulative Flag contract at each stopping point: Web; Web+User; Web+User+Root. The Web-only stage also verifies that the public source bundle reveals the Struts version and legacy upload configuration before the exploit is exercised. Worker deployment is outside this Lab's scope.
