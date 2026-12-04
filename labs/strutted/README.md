# Strutted — single-container HTB reproduction

Status: implementation in progress. The target is being built on lab/htb-strutted. The current commit contains the first application and runtime implementation; build, normal-business smoke, vulnerability validation and release acceptance are pending.

## Reference and fidelity

- Original: HTB Strutted, Linux / Medium, released 2025-01-23.
- Technical reference: 0xdf — HTB Strutted.
- Security advisory: Apache Struts S2-067 / CVE-2024-53677.
- The original downloadable application bundle is described in public writeups. This Lab does not redistribute that bundle or copy its custom source. The image-hosting business is independently implemented for TryToPwn.
- The vulnerable component is the real Apache Struts 6.3.0.1 release and its legacy FileUploadInterceptor. The upload action uses the actual Struts interceptor/parameter-binding path and file persistence; it is not a fake API or payload-string simulator.
- The application uses real SQLite persistence for image-to-share-link mappings, real Tomcat/JSP execution, Ubuntu OpenSSH, Nginx and tcpdump.

## Topology

One Ubuntu 22.04 target container:
- TCP/80: Nginx reverse proxy to loopback Tomcat 9.0 and Struts 6.3.0.1 WAR.
- TCP/22: OpenSSH for james.
- Local SQLite database for share-link metadata.
- Tomcat 8080 and SQLite are not published. Only HTTP and SSH are exposed.
- No second target container, Docker socket, host access or container escape is part of the Lab.

## Expected learning stages

1. Web Security: image upload and sharing workflow; genuine Struts file-upload parameter binding flaw; Tomcat execution context; configuration review and credential reuse; SSH login as james; User Flag.
2. Linux Privilege Escalation: audit james sudo permissions and the real tcpdump post-rotation helper boundary; Root Flag. The second Challenge reuses the User Flag rather than creating another one.

## Normal business acceptance

| Visible operation | Route | Expected behavior | Current verification |
|---|---|---|---|
| Home / uploader | / | Render upload form and format/size guidance | Pending |
| Image upload | POST /upload.action | Validate image content type and magic bytes; persist file and metadata | Pending |
| Share link | /s/{id} | Resolve an existing short ID from SQLite and render the image | Pending |
| Direct image | /uploads/{timestamp}/{name} | Serve uploaded image bytes | Pending |
| How it works | /how | Explain the ordinary upload/share flow | Pending |
| About us | /about | Present service information | Pending |
| Project bundle | /download.action | Return a real ZIP containing the Maven source/build context | Pending |
| Invalid upload / unknown share | Upload form /s/{id} | Show useful errors; unknown share returns 404 | Pending |

The copy-link control includes an HTTP-compatible fallback. No third-party CDN is required for the site's primary pages.

## Runtime identities and permissions

| Identity | Purpose | Expected boundary |
|---|---|---|
| tomcat | Runs the real Struts application | Can read Tomcat configuration and write application upload/database data; cannot read James or root Flags |
| james | SSH user | Can read User Flag and run the configured tcpdump sudo command |
| root | System administrator | Can read Root Flag |

The live Tomcat configuration intentionally retains a commented sample admin credential that is reused by the james SSH account, matching the documented credential-discovery stage. The sample configuration distributed from /download.action is not the live configuration. The runtime normalizes the tcpdump executable to /usr/sbin/tcpdump so the sudo rule retains the original command path.

## Flags and Challenge mapping

One image release is shared by two Challenge definitions:
- strutted-web: Web Security, ending at the James User Flag.
- strutted-linux: Linux Privilege Escalation, reusing the User Flag and adding the Root Flag.

The release generator synchronizes the immutable version manifest, image seed files and both Quiz answers. Flag values are fixed before merge; container startup does not generate or rotate them. The main image workflow only builds and publishes the already-validated contents.

## Known differences and constraints

- The custom Strutted application is independently reimplemented from public behavior and evidence; it is not claimed to be the original HTB source.
- The app keeps the observed home, How, About, upload, share and downloadable project-bundle workflows. The original clipboard behavior is improved for non-secure HTTP contexts.
- Exact Tomcat and Ubuntu package patch versions are recorded after the first successful image build. Struts 6.3.0.1 remains pinned because it is the vulnerable upstream component required by the Lab.
- The Root stage depends on the container retaining the normal Docker NET_RAW capability for packet capture and not setting no-new-privileges; no privileged mode is required.
- Full player-side exploitation has not yet been verified. Do not treat the code structure or installed version alone as proof that CVE-2024-53677 is exploitable in this application.
