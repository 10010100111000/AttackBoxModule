# HTB Soulmate — TryToPwn reconstruction

**Status:** merged into main in PR #221; GHCR publication enabled in PR #223. Full player-side E2E, business-flow and restart-persistence acceptance passed in [CI #47482320587](https://github.com/10010100111000/AttackBoxModule/actions/runs/47482320587). Published images: [soulmate-latest](ghcr.io/10010100111000/attackbox-labs:soulmate-latest) and [immutable commit tag](ghcr.io/10010100111000/attackbox-labs:soulmate-sha-50665f6bb34b); digest `sha256:04c4869c2663973a9f338381c500e234c5e1186746f271701dc7c24aaf943049` (publication CI [#47484330268](https://github.com/10010100111000/AttackBoxModule/actions/runs/47484330268)).

- Source write-up: https://0xdf.gitlab.io/2026/02/14/htb-soulmate.html
- Selected branch: \`lab/htb-soulmate\`
- Target: one Linux container, multiple real services, five immutable Flags and six Challenges.

## Reconstructed service layout

The target OS family is Ubuntu 22.04, matching the source machine's reported distribution. The web application uses PHP 8.1; Erlang/OTP 27.3.2 is built from its upstream source tag. The source write-up fingerprints Nginx 1.18.0 and OpenSSH 8.9p1; the acceptance log records the exact Jammy package revisions used by each build rather than claiming an unverified byte-for-byte match. The CrushFTP release is pinned separately as a proprietary build dependency.

| Service | Listener | Purpose |
|---|---:|---|
| Nginx + PHP-FPM + SQLite | TCP/80 | Soulmate dating-site business flow |
| CrushFTP | internal TCP/8080, routed by Nginx and not Docker-published | Vulnerable file-transfer WebInterface and VFS |
| OpenSSH | TCP/22 | ben user foothold |
| Erlang/OTP SSH daemon | loopback TCP/2222 | Erlang Shell running in the daemon's root process |
| EPMD | TCP/4369, all container interfaces | Erlang node discovery; not Docker-published |

Only TCP/22 and TCP/80 are exposed by the target. The FTP management host is \`ftp.soulmate.ttp\`; the main site is \`soulmate.ttp\`. Add both names to the player's hosts file, pointing at the assigned target IP.

The PHP dating application is a functional reconstruction of the public behavior described in the source write-up. It is not claimed to be the unavailable original source tree.

| Business flow | Route | Expected behavior |
|---|---|---|
| Public landing page | \`/\` | Marketing page, contact address and registration/sign-in entry points |
| Registration | \`/register.php\` | Validates input, creates a persistent account, then returns the user to sign-in |
| Sign-in | \`/login\` | Authenticates the stored account and starts a session |
| Account dashboard | \`/dashboard.php\` | Requires authentication and displays account details |
| Profile management | \`/profile.php\` | Updates name, biography, interests, phone and profile image |
| Sign-out | \`/logout.php\` | Validates CSRF, destroys the session and returns to sign-in |

The public landing page does not enumerate private member profiles. The full player-side workflow exercises registration, sign-in, dashboard/profile editing, valid and invalid profile-image uploads, logout, session enforcement, and persistence of the account/profile/image after a real container restart. The CrushFTP test separately creates an account through the actual CVE-2025-31161 endpoint, reads the Admin checkpoint through the VFS file-transfer API, uploads the fixed PHP checkpoint probe through VFS, and verifies that PHP-FPM executes it as `www-data`. The workflow then uses the discovered credential for the OpenSSH foothold, forwards loopback TCP/2222, verifies CVE-2025-32433 pre-authentication root execution, and independently verifies the authenticated Erlang REPL alternative.

## Intended learning path and Flags

1. **CrushFTP admin access** — reproduce the real CVE-2025-31161 authentication bypass and reach the management UI. In User Manager, create a read-only VFS mapping such as \`/admin-checkpoint\` to the real local directory \`/opt/crushftp/flags\`, then download \`admin.txt\` to retrieve the Admin Flag.
2. **VFS to PHP execution** — use the real CrushFTP User Manager/VFS to add a separate \`/webProd\` virtual path for the exploit-created admin account, mapped to the actual PHP document root; upload a PHP file and prove execution as \`www-data\`. The Web Flag is stored in the real application SQLite database at \`app_settings.web_flag\`, not in a standalone text file.
3. **Erlang credential discovery** — inspect the real Erlang SSH startup script and configuration. The Credential Flag is embedded as the \`TTP_CREDENTIAL_FLAG\` marker in \`start.escript\`, beside the real \`ben\` authentication configuration.
4. **OpenSSH foothold** — authenticate as \`ben\` and read \`/home/ben/user.txt\`.
5. **Erlang root access** — forward loopback TCP/2222 through the ben SSH session and exploit the vulnerable Erlang/OTP SSH service (CVE-2025-32433) to obtain unauthenticated root command execution and read /root/root.txt. The authenticated Erlang REPL remains a second, independently tested route.

The five Flags deliberately occupy different checkpoints: a CrushFTP-local file exposed through VFS, a SQLite application setting, an Erlang service-configuration marker, and the traditional User/Root files. The build seeds are mounted read-only with BuildKit and are not copied into an intermediate image layer as loose text files.

The selected runtime is **Erlang/OTP 27.3.2** (ERTS 15.2.5) with the **SSH application 5.2.9**. ERTS 15.2.5 is the runtime-system version, not the OTP patch version. The source is pinned to upstream commit 7b8942ef7b540bbd1393999e56d0e96b6ab3c276. OTP 27.3.2 / SSH 5.2.9 is affected by **CVE-2025-32433**; the first fixed OTP 27 release is 27.3.3 (SSH 5.2.10). The image, Docker build and health checks assert these exact versions.

The Erlang SSH daemon listens only on target loopback TCP/2222. After obtaining the ben OpenSSH foothold, the player forwards that loopback service and sends the pre-authentication SSH protocol message sequence for CVE-2025-32433. The intended Root path does not authenticate to the Erlang SSH service; the vulnerable server processes the channel request before authentication and executes it in the root-owned Erlang VM. CI verifies root command execution and reads the actual Root Flag through the public test endpoint.

The authenticated Erlang REPL route documented by the 0xdf walkthrough is retained as an alternate path: reuse the ben credential against loopback TCP/2222, then use the Erlang Shell's os:cmd("id") and file:read_file("/root/root.txt") functions. CI verifies this route independently as well. The primary challenge route and official HTB synopsis are CVE-2025-32433.

CVE-2025-54309 is not used as a required gate: the source research records a second CrushFTP authentication path, but its race behavior is not selected as the deterministic CI path. The primary CrushFTP gate is CVE-2025-31161.

## CrushFTP 10.8.0 build 4 source

The exact historical build is available in the Docker Hub image `netlah/crushftp:10.8.0_4`. No manual ZIP upload is required. The workflow pulls the pinned image digest, extracts `/tmp/crushftp.zip` from a stopped container, verifies `/tmp/__version.txt`, and passes the archive to BuildKit through a separate named context. The archive is bind-mounted only during extraction; it is not committed to Git or copied into an intermediate image layer.

The Soulmate target uses its own Ubuntu 22.04 + OpenJDK 17 runtime and runs the extracted real CrushFTP application under the dedicated `crushftp` service account. It does not inherit the third-party image's startup script, users, exposed ports or configuration. See [vendor source and provenance](vendor/README.md).

Full local build:

```sh
docker pull netlah/crushftp:10.8.0_4
source_container="$(docker create netlah/crushftp:10.8.0_4)"
docker cp "$source_container:/tmp/crushftp.zip" /tmp/CrushFTP10_10.8.0_4.zip
docker cp "$source_container:/tmp/__version.txt" /tmp/crushftp-version.txt
docker rm "$source_container"
grep -Fx "CrushFTP Version = 10.8.0_4" /tmp/crushftp-version.txt
mkdir -p /tmp/crushftp-build-context
cp /tmp/CrushFTP10_10.8.0_4.zip /tmp/crushftp-build-context/CrushFTP10_10.8.0_4.zip
CRUSHFTP_SHA256="$(sha256sum /tmp/CrushFTP10_10.8.0_4.zip | awk '{print $1}')"
docker buildx build --load -f labs/soulmate/Dockerfile \
  --build-context crushftp=/tmp/crushftp-build-context \
  --build-arg CRUSHFTP_SHA256="$CRUSHFTP_SHA256" \
  -t ttp-soulmate:local labs/soulmate
```

The CI builds the complete CrushFTP-containing image on an ephemeral runner and runs the player-side acceptance harness against that live container. It does not publish the image to GHCR. Public image publication remains disabled until the operator confirms the applicable redistribution/hosted-training permissions.

## Image and runtime constraints

- One target container; no Docker socket, privileged mode, host PID namespace or container escape.
- Multi-stage OTP build, pinned Erlang/OTP source version, health check and restart-safe data initialization.
- CrushFTP, when present, runs as an unprivileged service account in a dedicated webupload group. It can create files in the public document root but cannot traverse the private SQLite data directory or read the Erlang startup configuration. PHP-FPM can read the SQLite database and startup configuration and can write profile images; the exploit-created admin account's VFS mapping exposes the public document root for upload.
- Erlang SSH stays loopback-only at 127.0.0.1:2222. EPMD binds to all container interfaces on TCP/4369 as observed on the source host, but Docker does not publish that port. OpenSSH port forwarding is limited to 127.0.0.1:2222.
- The full CrushFTP image measured **308,087,799 bytes** (about **293.8 MiB**). The complete target used **182.2 MiB** RSS and **95 PIDs** under a 1 GiB CI memory limit. These are full-image measurements from CI #47439017337.


## References

- [0xdf — HTB Soulmate](https://0xdf.gitlab.io/2026/02/14/htb-soulmate.html) — authenticated Erlang REPL route and service investigation
- [Erlang/OTP security advisory — CVE-2025-32433](https://github.com/erlang/otp/security/advisories/GHSA-37cp-fgq5-7wc2)
- [CVE-2025-32433 technical write-up](https://www.0x00jeff.com/posts/erlang-otp-ssh-preauth-rce/)
- [CVE-2025-32433 proof of concept](https://github.com/0xPThree/cve-2025-32433)
## Independent Challenge entry and current audit

The Lab contains one integrated five-Flag Challenge plus five focused Challenges. Every Challenge is independently playable from a clean target. Later-stage Challenges repeat the prerequisite path and accumulate the Flags reached so far; they never require a previous Challenge's completion state.

| Challenge | Scope | Flag checkpoints |
|---|---|---|
| [社区平台安全审计](../../challenges/soulmate-full-chain/Soulmate Full Chain.md) | 完整 Web → User → Root 路径 | Admin、Web、Credential、User、Root |
| [文件门户权限审查](../../challenges/soulmate-crushftp-admin-access/File Portal Admin.md) | 文件门户管理区访问 | Admin |
| [文件写入边界审查](../../challenges/soulmate-php-webshell-upload/File Upload.md) | 文件门户写入影响社区应用 | Admin、Web |
| [服务身份资料审查](../../challenges/soulmate-erlang-credentials/Service Credentials.md) | 服务运行配置中的身份资料 | Admin、Web、Credential |
| [主机账户访问审查](../../challenges/soulmate-ssh-foothold/Host Account Access.md) | 主机普通账户访问 | Admin、Web、Credential、User |
| [系统服务权限审查](../../challenges/soulmate-erlang-ssh/System Service Access.md) | 主机最高权限 | Admin、Web、Credential、User、Root |

The integrated Challenge starts from the default public IP entry. The two Web-focused Challenges provide the actual virtual-host URLs they need; the non-Web Challenges do not disclose HTTP entry points.

**Audit-branch independent-path acceptance passed:** Soulmate core E2E Run #173 (`49673021137`) replayed all five focused paths against five sequentially started clean target containers. Each replay began at the public CrushFTP/Web entry, used a new transient CrushFTP account, and stopped at its own Admin, Web, Credential, User or Root Flag boundary. The User and Root scenarios independently replayed the PHP foothold and OpenSSH login; the Root scenario verified CVE-2025-32433 pre-authentication root execution and the authenticated Erlang Shell route. The final target restart also preserved the member account, edited profile and uploaded profile-image bytes. Runtime measurement: 194.7 MiB RSS and 94 PIDs under a 1 GiB limit. The independent normal-browser review also passed in Run #11 (`49674533198`): 51 desktop checks, no uncaught browser JavaScript errors, and screenshot/report artifacts uploaded.
