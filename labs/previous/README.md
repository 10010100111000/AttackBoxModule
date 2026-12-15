# Previous — HTB single-target reconstruction

**Status:** [PR #189](https://github.com/10010100111000/AttackBoxModule/pull/189) merged on 2026-12-03. The historical four-stage integrated E2E passed ([run #47154889678](https://github.com/10010100111000/AttackBoxModule/actions/runs/47154889678)); the main-branch image build and GHCR publication also passed ([run #47160031646](https://github.com/10010100111000/AttackBoxModule/actions/runs/47160031646)). Those runs prove the integrated path, not that each focused Challenge stops at its own Flag. This is an independent reconstruction from public evidence, not an official HTB image.

## Sources and fidelity

- HTB machine: https://www.hackthebox.com/machines/previous
- Primary walkthrough: https://0xdf.gitlab.io/2026/01/10/htb-previous.html
- Next.js advisory: https://github.com/vercel/next.js/security/advisories/GHSA-f82v-jwr5-mffw

The original target exposes SSH and an Nginx-hosted PreviousJS website. Its public product page routes users to sign-in; the protected docs contain `/docs`, `/docs/content/getting-started`, `/docs/content/examples`, `/docs/components/layout` and `/docs/components/sidebar`. The Examples page downloads `/api/download?example=hello-world.ts`. Public writeups identify Next.js 15.2.2, NextAuth 4.24.11, a genuine download path traversal, a hard-coded `jeremy` password fallback in the compiled NextAuth handler, SSH password reuse, and a sudo Terraform rule that preserves HOME and loads a user-controlled Terraform CLI configuration.

The original complete application source is not publicly available. The normal PreviousJS site, documentation and download handler are independently reconstructed. The security boundaries are real components: vulnerable Next.js 15.2.2 middleware, NextAuth Credentials, a real path-joining file read, OpenSSH, Terraform 1.8.5, and a real Terraform Provider binary built with the HashiCorp Plugin SDK. The runtime uses Ubuntu 22.04 packages for Nginx and OpenSSH to stay close to the original host family.

**Root-path fidelity note:** the original HTB writeup uses a malicious Terraform Provider to obtain a SUID root shell. This reconstruction uses a custom, real Plugin SDK Provider that reads a root-only file through a symlink and copies it into the public examples directory. It preserves the vulnerable `source_path` validation and root-context Provider execution, but it is a documented teaching reconstruction, not the original SUID-shell payload. See `source-lock.json`.

## Four distinct Flags

| Stage | Learning boundary | Actual target |
|---|---|---|
| 1 | CVE-2025-29927 bypass of Next.js Middleware authorization | Flag displayed in protected `/docs/content/examples` |
| 2 | Directory traversal in the real example-download API | Standalone `flag2.txt` beside the compiled NextAuth handler in `.next/server/pages/api/auth/` |
| 3 | Inspect the compiled NextAuth handler, recover the configured account credential, then authenticate over OpenSSH | `/home/jeremy/user.txt` |
| 4 | Abuse the sudo Terraform rule and weak path validation with a symlink to read a root-only file through the real provider | `/root/root.txt`, copied to the public examples directory by the provider running as root |

Flag 2 is intentionally a separate `flag2.txt`. It is adjacent to the compiled authentication handler but is not embedded in JavaScript. Players can read it directly with the download traversal; source inspection is only required to discover the SSH credential for Flag 3.

## Runtime topology

- One Linux Docker image and one target container.
- Nginx TCP/80 reverse-proxies the actual Next.js standalone server on loopback TCP/3000.
- OpenSSH TCP/22 provides the real `jeremy` account.
- No database, Chromium, second target, nested Docker or Worker changes.
- Next.js is pinned to 15.2.2 and NextAuth to 4.24.11. Terraform is pinned to 1.8.5. The Terraform provider is a real Plugin SDK executable.
- The app hostname is `previous.test`, not the original HTB hostname. The player must map the target IP to `previous.test` in the local hosts file.

## Ordinary Web behavior

The public landing page, sign-in page, Docs overview, Getting Started guide, Examples page and example download are working routes. The sign-in flow uses the real NextAuth Credentials provider and issues a normal JWT session. The protected documentation and download endpoint are guarded by NextAuth middleware. The vulnerable download route joins a user-controlled relative path to the examples directory without canonical-path confinement.

## Build and local run

    docker build --pull -t ttp-previous:local -f labs/previous/Dockerfile labs/previous
    docker run --rm -d --name previous --memory 512m --cpus 2 --pids-limit 160 -p 127.0.0.1:8080:80 -p 127.0.0.1:2222:22 ttp-previous:local

Add `127.0.0.1 previous.test` to the local hosts file when testing the published ports.

## CI acceptance

`.github/workflows/previous-e2e.yml` uses one isolated target and a separate non-root attacker. It must prove:
- Normal unauthenticated access to Docs and the download API is redirected to sign-in.
- Normal valid NextAuth login works.
- The real Next.js 15.2.2 middleware bypass returns the protected Examples page and exact Flag 1.
- The genuine download path traversal reads a real system file, `flag2.txt`, and the compiled NextAuth handler over HTTP.
- The credential recovered from the compiled handler authenticates over real SSH and retrieves the exact User Flag.
- `jeremy` cannot directly read `/root/root.txt`.
- The sudo Terraform command uses the preserved HOME configuration and real Provider; a symlink passes the weak `source_path` validation, the Provider reads the root-only file, and the player retrieves the exact Root Flag through the normal public examples path.
- Manifest, image seeds and all Challenge answers match the immutable release version.

The dedicated E2E starts the same target image with `TTP_E2E=1`; the entrypoint adds Terraform's `-auto-approve` CLI argument to the SSH session environment so the CI player can exercise the exact sudo command non-interactively. Normal player launches do not set this variable and retain Terraform's ordinary approval prompt.

The current audit workflow runs five separate clean target instances: `web` stops after the Docs Flag, `file` repeats the Docs bypass and stops after `flag2.txt`, `user` repeats both Web stages and stops after the SSH User Flag, `root` repeats all prerequisites and stops after the Terraform Root Flag, and `integrated` retrieves all four Flags. It also validates each Challenge's category, tags, direct entry, host mapping, progressive Hint and ordered Flag answers. Current independent-stage acceptance #107 (Run 49477987398) is pending; the historical integrated run is not used as a substitute. Component versions, reconstruction boundaries and pinning gaps are recorded in `labs/previous/source-lock.json`.

The merged target image is approximately 154 MB. The dedicated four-stage E2E and main-branch GHCR publication both passed. No Worker deployment is claimed.


## Navigation and example fidelity review

The public Read the Docs and footer Documentation links now point to the protected `/docs` route, allowing NextAuth middleware to redirect anonymous visitors and letting authenticated users reach the documentation directly. The footer only advertises implemented destinations; the former nonfunctional Community and Status labels were removed. The downloadable TypeScript starter and its on-page sample now agree on the `App` import and constructor. The Flag remains in the same protected Examples page and is described as a release fingerprint rather than an explicit verification token.
