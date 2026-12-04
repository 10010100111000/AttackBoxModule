# HTB Soulmate — reconstruction plan

Status: implementation in progress  
Source: https://0xdf.gitlab.io/2026/02/14/htb-soulmate.html  
Branch: `lab/htb-soulmate`

## Scope

Reconstruct one Linux Docker target that preserves the source machine's real service boundaries and attack surfaces. The target is a PHP dating application behind Nginx, a real CrushFTP instance on the `ftp.soulmate.htb` virtual host, OpenSSH, and a root-owned Erlang SSH daemon bound only to loopback on TCP/2222.

Do not replace CrushFTP or Erlang SSH with mock HTTP handlers, shell scripts that imitate their output, or a fake REPL. Do not expose TCP/2222 publicly. Do not add container/host escape mechanics.

## Evidence-backed attack path

1. **Recon / virtual host discovery** — TCP/22 OpenSSH and TCP/80 Nginx; `soulmate.htb` redirects to the canonical web host. Host-header discovery reveals `ftp.soulmate.htb`.
2. **CrushFTP administrative access** — the source writeup demonstrates two distinct authentication-bypass paths: CVE-2025-31161 (crafted AWS-style Authorization/session handling) and CVE-2025-54309 (AS2 validation race). They are alternative techniques, not two required sequential stages. Pin a historically vulnerable CrushFTP release and prove the selected bypass against the actual running service.
3. **Web foothold** — authenticated CrushFTP administration permits creating a VFS mount with upload access to the real web application directory (`/app/webProd`). Uploading a PHP webshell gives code execution as `www-data`. Preserve the genuine PHP application and profile/registration behavior.
4. **User** — inspect the deployed Erlang SSH daemon configuration and discover the hard-coded `ben` credential. The same credential authenticates to the real OpenSSH service as `ben`.
5. **Root** — the Erlang SSH daemon listens on `127.0.0.1:2222`, authenticates `ben`, and starts an Erlang Eshell in a process running as root. The REPL's standard library provides the root boundary; acceptance must prove root identity and read the root Flag through Erlang itself.

## Flag and Challenge plan

Use four immutable, versioned Flags, each placed after a meaningful independently verifiable checkpoint:

| Flag | Checkpoint | Intended retrieval context |
|---|---|---|
| `web_admin` | CrushFTP administrative access is obtained through the vulnerable authentication flow | Authenticated CrushFTP admin state / admin-only audit record |
| `web_shell` | PHP upload path is achieved and the uploaded PHP executes as `www-data` | PHP application response from the real webshell execution |
| `user` | `ben` authenticates through OpenSSH using the discovered credential | `/home/ben/user.txt` |
| `root` | Root-owned Erlang SSH Eshell is reached and executes as UID 0 | `/root/root.txt`, readable through Erlang |

The first two are explicit TryToPwn teaching checkpoints; they do not replace or alter the original User/Root progression. Challenge records should accumulate naturally: vhost discovery, CrushFTP bypass, VFS/upload-to-PHP execution, credential reuse/SSH, and Erlang REPL privilege boundary. Final count and IDs must be reconciled with the canonical challenge taxonomy during implementation.

## Runtime and isolation requirements

- One target container; no helper target containers and no Docker socket.
- Nginx routes `soulmate.htb` to the PHP application and `ftp.soulmate.htb` to CrushFTP.
- Publicly exposed target ports are 22 and 80 only. Erlang SSH/2222 is loopback-only.
- Keep CrushFTP's persistent configuration/data and the web root in deterministic paths. The FTP virtual filesystem must permit the vulnerable admin-created mount to reach the intended web root, without granting arbitrary host filesystem access.
- Run the Erlang SSH daemon as root because that is the actual privilege boundary being taught. Keep the script/config root-owned and non-writable by `www-data` and `ben`.
- Use a minimal, pinned base/runtime and multi-stage build where practical; include health checks and restart-safe initialization.
- Never claim a package is the exact original build unless its version and behavior are verified. The original writeup identifies Ubuntu 22.04 from service fingerprints, OpenSSH 8.9p1 Ubuntu 3ubuntu0.13, Nginx 1.18.0, and Erlang/OTP 27.2.5 (ERTS 15.2.5). Exact CrushFTP build remains to be established from independent evidence.

## Acceptance gates

1. Image builds reproducibly; container starts and restarts; health checks pass.
2. Nginx serves the real dating application and routes the FTP virtual host to the real CrushFTP UI.
3. Registration/login/profile flows work; persistence survives restart.
4. The selected CrushFTP CVE is reproduced against the pinned real release, and a newly created admin account can log in and perform the expected VFS administration. A success-looking exploit response alone is insufficient.
5. Through the real CrushFTP UI/API, create the intended VFS mount and upload a PHP file into the actual web root; request execution proves `www-data` identity.
6. Read the Erlang daemon source/config as the web foothold; prove the credential authenticates to real OpenSSH as `ben`; retrieve the User Flag.
7. From `ben`, connect to loopback TCP/2222 and prove the real Erlang Eshell runs as UID 0; retrieve the Root Flag through Erlang's file API.
8. Every Flag matches the immutable release manifest and corresponding Challenge answer. Include per-stage tests plus one uninterrupted player-side Web → User → Root E2E.
9. Verify only TCP/22 and TCP/80 are published; TCP/2222 remains loopback-only. No privileged container, host PID, SYS_ADMIN, or Docker socket.

## Open implementation questions

- Confirm the exact vulnerable CrushFTP release and distribution/licensing route. Do not bundle or redistribute a proprietary binary without a permitted source.
- Compare CVE-2025-31161 and CVE-2025-54309 on the chosen release; choose one deterministic primary acceptance route and document the other as an optional alternate only if both are genuinely reproducible.
- Determine the smallest real CrushFTP runtime/dependency footprint and measure the built image before optimizing.
- Reconstruct the PHP app from available public evidence/assets; document unavoidable differences rather than inventing undocumented behavior.
