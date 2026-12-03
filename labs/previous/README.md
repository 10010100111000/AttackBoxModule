# Previous — HTB single-target reconstruction

**Status:** implementation started on `lab/htb-previous`; no PR opened yet. This is an independent reconstruction from public evidence, not an official HTB image.

## Sources and fidelity boundary

- HTB machine: https://www.hackthebox.com/machines/previous
- Primary technical walkthrough: https://0xdf.gitlab.io/2026/01/10/htb-previous.html
- Next.js advisory: https://github.com/vercel/next.js/security/advisories/GHSA-f82v-jwr5-mffw

The public reference documents this target shape: Ubuntu Linux, Nginx, OpenSSH, a PreviousJS product site, a sign-in page, a protected documentation portal, Next.js 15.2.2, a download API with path traversal, a NextAuth configuration containing a hard-coded `jeremy` password fallback, SSH access as `jeremy`, and a sudo Terraform rule using a user-controlled CLI configuration. The original app source is not publicly available as a complete upstream repository; normal product pages and the vulnerable download handler will therefore be independently reconstructed. The Next.js version and middleware vulnerability must be verified against the actual built image, not inferred from a banner.

## One target, four Flags

| Stage | Boundary and player action | Target |
|---|---|---|
| 1 | Bypass Next.js Middleware authentication and open the real protected documentation content | Flag displayed in the protected Examples/docs page |
| 2 | Exploit the genuine download endpoint path traversal and read a nearby file without further source analysis | `/app/.next/server/pages/api/auth/flag2.txt` |
| 3 | Continue enumerating the compiled NextAuth handler, recover the actual configured `jeremy` credential, SSH in, and read the user Flag | `/home/jeremy/user.txt` |
| 4 | Abuse the real sudo Terraform CLI configuration / provider development override trust boundary to obtain UID 0 and read the root Flag | `/root/root.txt` |

Flag 2 is deliberately a standalone `flag2.txt` beside the compiled NextAuth handler. Do not hide it inside the JavaScript bundle or require deminification to obtain it. Deeper inspection of `[...nextauth].js` remains necessary only for the SSH foothold. The file must be copied into the final runtime image at build time and be reachable only through the genuine vulnerable download route; no extra endpoint or test backdoor.

## Intended service topology

- One Linux Docker target and one image.
- Nginx on TCP/80 reverse-proxies the real Next.js application.
- OpenSSH on TCP/22 for the later user stage.
- No database, Chromium, nested Docker, Worker changes, or second target container.
- Multi-stage Node build; install only runtime dependencies in final image. Terraform and the provider test mechanism are required only if they are genuinely part of the reproduced root boundary; measure them before accepting the image.

## Implementation and acceptance gates

1. Pin the affected Next.js release and prove the Middleware bypass against that actual release; record Node, Next.js, NextAuth and OS package versions.
2. Implement ordinary homepage, sign-in, Docs navigation, Examples content and real download behavior before the exploit tests.
3. Confirm the download route has a real path traversal bug and can read both the nearby `flag2.txt` and the compiled NextAuth handler through HTTP.
4. Confirm the compiled handler contains the real authentication logic and the SSH credential used by `jeremy`; no unrelated hard-coded shortcut credential.
5. Reproduce the sudoers Terraform rule and CLI configuration trust boundary with the real Terraform executable. E2E must obtain UID 0 through Terraform; do not replace it with a fake root endpoint or direct file read.
6. Generate four immutable release Flags and synchronize the image seeds, Manifest and Challenge answers.
7. Run one isolated target with an independent non-root network attacker. Verify all four distinct stages through the actual player interfaces, exact Flag matches, normal business routes, restart/health, image size, memory and PID count.
8. Create one PR only after the Lab is complete and the final commit has green engineering and per-stage E2E checks. Do not open incremental PRs for planning or partial implementation.

## Current verification

Not yet built or tested. No Flag Manifest, Challenge answer, Docker image, E2E evidence, GHCR publication or Worker deployment is claimed.
