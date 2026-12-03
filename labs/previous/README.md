# Previous — HTB single-target reconstruction

**Status:** implementation in progress on branch lab/htb-previous; no PR opened. This is an independent reconstruction from public evidence, not an official HTB image.

## Sources and verified original behavior

- HTB machine: https://www.hackthebox.com/machines/previous
- Primary walkthrough: https://0xdf.gitlab.io/2026/01/10/htb-previous.html
- Next.js advisory: https://github.com/vercel/next.js/security/advisories/GHSA-f82v-jwr5-mffw

The original target exposes SSH and an Nginx-hosted PreviousJS website. The public site has a sign-in page and a protected documentation portal with /docs, /docs/getting-started, and /docs/examples. The Examples page links to /api/download?example=hello-world.ts. The walkthrough identifies Next.js 15.2.2, NextAuth 4.24.11, a download-path traversal, a hard-coded jeremy credential in the compiled NextAuth handler, and a sudo Terraform rule that preserves the user's environment and reads a user-controlled Terraform CLI configuration.

The original complete application source is not publicly available. The ordinary PreviousJS site, docs and download handler are independently reconstructed. The important security components and boundaries are real: Next.js 15.2.2, NextAuth 4.24.11, a real NextAuth Credentials provider, a real path-joining file read, OpenSSH, Terraform 1.8.5, and a real Terraform provider built with the HashiCorp Plugin SDK. The target runtime uses Debian Bookworm slim rather than claiming byte-identical Ubuntu packages.

## Four distinct Flag stages

| Stage | Learning boundary | Actual target |
|---|---|---|
| 1 | Next.js Middleware authentication bypass | Flag rendered by the protected /docs/examples page |
| 2 | Directory traversal in the real example download route | Standalone flag2.txt beside the compiled NextAuth handler in .next/server/pages/api/auth/ |
| 3 | Inspect the compiled NextAuth handler, recover the configured account credential, then authenticate over OpenSSH | /home/jeremy/user.txt |
| 4 | Abuse the sudo Terraform command, preserved HOME/TF_VAR_source_path, writable .terraformrc, and provider development override; use a symlink to make the root provider read the protected file | /root/root.txt, copied by the genuine provider into the existing public example file and retrieved over HTTP |

Flag 2 is intentionally a separate flag2.txt. It is adjacent to the compiled authentication handler but is not embedded in the JavaScript bundle. Players can read it directly with the download traversal; source inspection is only required to discover the SSH credential for Flag 3.

## Runtime topology

- One Linux Docker image and one target container.
- Nginx TCP/80 reverse-proxies the actual Next.js standalone server on loopback TCP/3000.
- OpenSSH TCP/22 provides the real jeremy account.
- No database, Chromium, second target, nested Docker or Worker changes.
- Next.js is pinned to 15.2.2 and NextAuth to 4.24.11. Terraform is pinned to 1.8.5. The provider is compiled as a real Terraform Plugin SDK executable.
- The app hostname is previous.test, not the original HTB hostname. The player must map the target IP to previous.test in the local hosts file.

## Ordinary Web behavior

The public landing page, sign-in page, Docs overview, Getting Started guide, Examples page and example download are implemented as working routes. The sign-in flow uses the real NextAuth Credentials provider and issues a normal JWT session. The protected documentation and download endpoint are guarded by NextAuth middleware. The vulnerable download route joins a user-controlled relative path to the examples directory without canonical-path confinement.

## Build and local run

    docker build --pull -t ttp-previous:local -f labs/previous/Dockerfile labs/previous
    docker run --rm -d --name previous --memory 512m --cpus 2 --pids-limit 160 -p 127.0.0.1:8080:80 -p 127.0.0.1:2222:22 ttp-previous:local

Add 127.0.0.1 previous.test to the local hosts file when testing the published ports.

## CI acceptance

.github/workflows/previous-e2e.yml uses one isolated target and a separate non-root attacker. It must prove:
- Normal unauthenticated access to Docs and the download API is redirected to sign-in.
- Normal valid NextAuth login works.
- The genuine Next.js 15.2.2 middleware bypass returns the protected Docs page and exact Flag 1.
- The genuine download path traversal reads flag2.txt and the compiled NextAuth handler over HTTP.
- The credential recovered from the compiled handler authenticates over real SSH and retrieves the exact User Flag.
- jeremy cannot directly read /root/root.txt.
- The actual sudo Terraform command runs the real custom provider as root; a symlinked source path passes the weak Terraform validation, the provider reads the root-only file and copies it into the existing public example path, and an ordinary HTTP GET retrieves the exact Root Flag.
- Manifest, image seeds and all Challenge answers match the immutable release version.

The current branch has not yet passed Docker build or E2E. No successful CI run, image-size measurement, GHCR publication or Worker deployment is claimed.
