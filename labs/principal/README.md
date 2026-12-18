# Principal — full-chain HTB reconstruction

## Status

- Implementation branch: `lab/htb-principal-full-chain`; consolidated PR [#258](https://github.com/10010100111000/AttackBoxModule/pull/258) is merged into `main` as `c6492af8901807155d5f7e606b0932a0a6b0f912`.
- PR #252 remains the historical Web-only 0.1.0 release. The completed full-chain release is 1.0.0 and adds the real SSH User and SSH CA Root stages.
- Current scope: one Linux Docker target, real HTTP and OpenSSH services, three distinct progressive Challenge/Flag stages.
- Original HTB application source has not been located. The employee portal UI/business logic are reconstructed; the vulnerable pac4j-jwt dependency and OpenSSH/SSH CA mechanisms are real.
- Final PR-head full-chain acceptance: [CI #47932664903](https://github.com/10010100111000/AttackBoxModule/actions/runs/47932664903) passed on `b4676113af94ca5e87661869ae760037f812d7d2`, including desktop Chromium, all three player-side Flags, restart replay and the patched 6.3.3 control.
- Main-branch GHCR publication: [CI #47978302542](https://github.com/10010100111000/AttackBoxModule/actions/runs/47978302542) passed. Published `ghcr.io/10010100111000/attackbox-labs:principal-latest` and `ghcr.io/10010100111000/attackbox-labs:principal-sha-c6492af89018`; digest `sha256:9ad53f585b907cdfcef1b609f615553ec290926b9d098a9f68e4fb539e0d8476`.
- Worker deployment and production networking remain outside this Lab's acceptance scope.
## Source fidelity

- HTB machine: https://www.hackthebox.com/machines/principal
- Public walkthrough: https://0xdf.gitlab.io/2026/03/30/htb-principal.html
- pac4j security advisory: https://www.pac4j.org/blog/security-advisory-pac4j-jwt-jwtauthenticator.html
- CVE-2026-29000: https://nvd.nist.gov/vuln/detail/CVE-2026-29000
- Independent pac4j reproducer: https://github.com/rootdirective-sec/CVE-2026-29000-Lab

The target preserves the observed attack boundaries:

- Real `org.pac4j:pac4j-jwt:6.0.3` `JwtAuthenticator` is exercised through its public JWKS and actual HTTP authentication path. A compact nested PlainJWT (`alg: none`) with the published JWE headers was rejected by the current target: `EncryptedJWT.getJWTClaimsSet()` requires the decrypted payload to be a JSON object. The acceptance harness now tests the unsigned JSON Claims Set payload against 6.0.3 and the patched 6.3.3 control. Current audit Run #49515972197 passed the real vulnerable target, all three independent player modes, restart persistence, and the patched negative control.
- The administrator settings API exposes the deployment credential and SSH CA path; the same credential is the password for the real `svc-deploy` Linux account.
- `svc-deploy` is a member of `deployers`, which can read the real SSH CA private key and sshd policy.
- OpenSSH trusts certificates signed by that CA. Root permits certificate authentication while password login is prohibited; no explicit `AuthorizedPrincipalsFile` allowlist is configured.

The original UI and ordinary application behavior are reconstructed with Java 17, Spring Boot 3.4.3, Jetty and H2. Version metadata is intentionally documented: the HTB fingerprint and independent reproducer support 6.0.3, while the reviewed GitHub Advisory Maven range starts at 6.0.4.1; this target pins 6.0.3 and demonstrates the exact behavior with its own player-side E2E. The host layer uses an Ubuntu 24.04-based Temurin runtime with OpenSSH. No fake SSH endpoint, custom token parser, hard-coded HTTP Flag route, or simulated certificate authentication is used.

## Web routes and normal business acceptance

The public portal and its normal employee/manager paths are tested independently of the vulnerable administrator path. The expected 403 responses below are authorization behavior, not application errors.

| Player-visible entry | Route/API | Expected normal behavior | Actual verification | Result |
|---|---|---|---|---|
| Home / About / Help / Login navigation | `GET /`, `GET /about`, `GET /help`, `GET /login` | Public pages render and navigation reaches each page | Desktop Chromium checks HTTP 200, page titles, headings and navigation | PASS |
| Announcements | `GET /api/announcements` | Public announcement list returns persisted records | Browser and independent HTTP client both verify the three seeded announcements | PASS |
| Employee sign-in | `POST /api/auth/login` | Analyst and manager receive normal Bearer tokens | Chromium and independent player client log in as both roles | PASS |
| Dashboard | `GET /api/dashboard` | Authenticated user sees their own role and dashboard metrics | Browser verifies analyst `USER` and manager `MANAGER` views | PASS |
| My profile | `GET /api/profile`, `PUT /api/profile` | User reads and updates only their own profile; change persists | Chromium saves, reloads and re-reads the profile; persistence test repeats after restart | PASS |
| Employee directory | `GET /api/users?q=operations` | Manager searches only their own department; ordinary analyst is denied | Chromium verifies analyst receives 403 and manager sees only Operations rows | PASS |
| Security settings | `GET /api/settings` | Ordinary analyst receives 403; administrator can view security/infrastructure settings and audit record | Chromium verifies analyst denial; independent player E2E verifies administrator-only access and Web Flag retrieval | PASS |
| Public signing/encryption key | `GET /api/auth/jwks` | Returns only the public RSA JWK used by the portal | Independent player client checks public key parameters and uses it to construct the unsigned JSON-claims JWE test | PASS |
| Health | `GET /health` and Docker HEALTHCHECK | Returns `ok`; HTTP and SSH listeners are ready | CI startup loop and Docker health status | PASS |
| SSH service | TCP/22 | Real OpenSSH accepts the seeded `svc-deploy` credential | Independent Paramiko player connects, reads User Flag and confirms Root Flag is denied | PASS |

Historical evidence: [Principal full-chain CI #47931263363](https://github.com/10010100111000/AttackBoxModule/actions/runs/47931263363). Current audit evidence: [independent-stage acceptance #49515972197](https://github.com/10010100111000/AttackBoxModule/actions/runs/49515972197). The dedicated player test previously validated the administrator-to-SSH-to-root path; the current audit corrected the token-payload test against the exact pac4j parser behavior; the table above records the ordinary business paths and their expected authorization boundaries.

## Three Flags and three Challenges

| Stage | Learning objective | Target location |
|---|---|---|
| Web | CVE-2026-29000: JWE claims-set authentication bypass / missing inner signature validation | Admin-only audit record returned by `GET /api/settings` |
| User | Application credential disclosure and cross-service password reuse | `/home/svc-deploy/user.txt` |
| Root | `deployers` group reads SSH CA private key; forge a root user certificate | `/root/root.txt` |

The immutable 0.1.0 Web-only release is retained. Release 1.0.0 contains the same Web Flag plus new User and Root Flags. The release manifest, baked seeds and all Challenge answers are checked together.

## Runtime topology

- One target image and one Linux container.
- HTTP employee portal on TCP/8080.
- OpenSSH on TCP/22.
- Java application runs as UID 10001 (`principal`); sshd starts as root to provide real system-account authentication.
- `svc-deploy` is UID 1001 and belongs to the `deployers` group.
- SSH CA private key is root-owned, group-readable by `deployers` (0640); CA directory is root:deployers (2750, setgid) so newly generated CA files inherit the deployers group.
- A unique RSA 4096-bit CA keypair is generated on first container start and persists across restarts in that container's writable layer; it is not baked into the shared image. SSH host keys are generated at container startup.
- No Docker socket, host networking, privileged mode, host filesystem mount or Worker compromise is involved.

## Build and run

```bash
$ docker build --pull --build-arg PAC4J_VERSION=6.0.3 -t ttp-principal:local -f labs/principal/Dockerfile labs/principal
$ docker run -d --name principal --memory 768m --cpus 2 --pids-limit 160 \
    --security-opt no-new-privileges --cap-drop ALL \
    --cap-add SETUID --cap-add SETGID --cap-add SYS_CHROOT --cap-add NET_BIND_SERVICE \\
    -p 127.0.0.1:8080:8080 -p 127.0.0.1:2222:22 \
    -v principal-data:/var/lib/principal ttp-principal:local
$ docker inspect -f '{{.State.Health.Status}}' principal
```

The target exposes HTTP on 8080 and SSH on 22. The local example maps container SSH/22 to host port 2222. The application database volume is optional for first boot but demonstrates persistence across container recreation.

## Measured footprint (CI)

Measured on the Ubuntu 24.04 GitHub Actions runner in [CI #47930061737](https://github.com/10010100111000/AttackBoxModule/actions/runs/47930061737); these are CI-host measurements, not production Worker measurements.

- Image size: **362,943,467 bytes** (approximately 346.1 MiB).
- Time from container start to HTTP health + SSH readiness: **8 seconds**.
- Idle runtime memory after startup: **139.7 MiB / 768 MiB**.
- Process count: **31 PIDs / 160**.
- Enforced limits: **2 vCPU, 768 MiB RAM, 160 PIDs**.

## Acceptance

The dedicated workflow must verify:

1. Public pages, login, user/manager authorization, directory and profile persistence, including the desktop Chromium browser smoke.
2. The unsigned JSON Claims Set encrypted directly inside an RSA-OAEP-256/A128GCM JWE with `cty: JWT` and `kid: enc-key-1` is tested against real pac4j-jwt 6.0.3.
3. The same unsigned JSON-claims JWE, including `cty: JWT` and the published `kid`, is rejected by pac4j-jwt 6.3.3.
4. The Web Flag is returned only by the administrator-only audit API.
5. The directory identifies `svc-deploy`; administrator settings disclose the credential and SSH CA context.
6. The disclosed credential opens a real OpenSSH session as `svc-deploy`; the player retrieves the User Flag and cannot read the Root Flag.
7. Group enumeration exposes the CA key and sshd configuration with exact ownership/mode checks.
8. The player copies the real CA private key, signs a root-principal certificate and authenticates to root through OpenSSH, retrieving the Root Flag.
9. The three release Flags match all target seeds and Challenge answers.
10. After target restart, the Web FlagVault rehydrates from H2 and the complete Web → SSH → Root path still passes.

The patched 6.3.3 control checks normal business paths and rejects the exact unsigned JSON-claims JWE; the vulnerable 6.0.3 target runs Web, User and Root modes against separate clean targets, then repeats the Root path after container restart. Latest verified full-chain evidence is final PR-head CI #47932664903 on b4676113af94ca5e87661869ae760037f812d7d2; PR #258 merged as c6492af8901807155d5f7e606b0932a0a6b0f912, and main GHCR publication #47978302542 passed. Worker deployment and production networking remain outside this Lab's acceptance scope.
