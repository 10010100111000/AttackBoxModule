# HTB Principal — full-chain Lab production plan

## Current decision

The earlier PR #252 is retained as the historical Web-only 0.1.0 release. The full-chain Principal machine is complete: consolidated PR [#258](https://github.com/10010100111000/AttackBoxModule/pull/258) has been merged into `main` as `c6492af8901807155d5f7e606b0932a0a6b0f912`, and release 1.0.0 has been published.

- Implementation branch: `lab/htb-principal-full-chain` (merged; retained as implementation history).
- Final PR-head acceptance: [CI #47932664903](https://github.com/10010100111000/AttackBoxModule/actions/runs/47932664903) passed on `b4676113af94ca5e87661869ae760037f812d7d2`, including the three-Flag player path, desktop Chromium, restart replay and the patched pac4j-jwt 6.3.3 rejection control.
- Main-branch image publication: [CI #47978302542](https://github.com/10010100111000/AttackBoxModule/actions/runs/47978302542) passed and pushed `ghcr.io/10010100111000/attackbox-labs:principal-latest` and `ghcr.io/10010100111000/attackbox-labs:principal-sha-c6492af89018`.
- Image digest: `sha256:9ad53f585b907cdfcef1b609f615553ec290926b9d098a9f68e4fb539e0d8476`.
- The original HTB application source was not located; the employee portal UI/business logic are reconstructed, while the vulnerable pac4j component and OpenSSH/Linux authentication mechanisms are real.
- Worker deployment and production networking remain outside this Lab's acceptance scope.
## Source-first attack chain

Public HTB synopsis and technical walkthroughs establish this path:

1. **Web administrator** — discover `pac4j-jwt/6.0.3` and `/api/auth/jwks`; construct a JWE using the public RSA key with `RSA-OAEP-256` and `A256GCM`, encrypting a raw JSON Claims Object as the plaintext; obtain administrator API access.
2. **SSH user** — enumerate the employee directory and settings; discover the `svc-deploy` service account and the `encryptionKey` value reused as its system password; authenticate through real OpenSSH and retrieve User Flag.
3. **SSH CA root** — discover `deployers` group membership and group-readable `/opt/principal/ssh/ca`; inspect `TrustedUserCAKeys`, `PermitRootLogin prohibit-password` and the absence of an explicit `AuthorizedPrincipalsFile`; sign a certificate for principal `root` and authenticate over OpenSSH.

References:
- HTB: https://www.hackthebox.com/machines/principal
- 0xdf: https://0xdf.gitlab.io/2026/03/30/htb-principal.html
- NVD: https://nvd.nist.gov/vuln/detail/CVE-2026-29000
- pac4j advisory: https://www.pac4j.org/blog/security-advisory-pac4j-jwt-jwtauthenticator.html
- Independent library PoC: https://github.com/rootdirective-sec/CVE-2026-29000-Lab

## Verified JWE payload structure

The original player-side CVE reproducer and the target's real pac4j-jwt 6.0.3 acceptance establish that the JWE plaintext is a raw JSON Claims Object, not a nested compact PlainJWT. An earlier branch revision tried the compact PlainJWT form and CI rejected it with `Payload of JWE object is not a valid JSON object`; that attempt was reverted.

- Outer JWE key management: `RSA-OAEP-256`
- Outer JWE content encryption: `A256GCM`
- Plaintext: compact JSON Claims with `sub=admin`, `role=ROLE_ADMIN`, `iss=principal-platform`, `iat` and `exp`
- Normal application-issued tokens continue to use `A128GCM`
- The same raw-claims JWE is tested against pac4j-jwt 6.3.3 and must be rejected

Do not describe this as a JWE-wrapped PlainJWT in player-facing docs or test names.

## Implementation boundaries

- Keep the current Java/Spring Boot/Jetty/H2 employee portal reconstruction and genuine upstream pac4j dependency.
- Keep the public pages, login, dashboard, profile, directory and settings API functional.
- Add a real `svc-deploy` Linux user, password authentication through OpenSSH, and the original credential-reuse relationship.
- Add a real `deployers` group, an RSA 4096-bit OpenSSH user CA private/public key pair, group-readable CA material and the original sshd trust configuration (`UsePAM yes`, `TrustedUserCAKeys`, `PermitRootLogin prohibit-password`).
- Run the Java application as an unprivileged `principal` account. Start sshd as root in the same container. Do not use privileged mode or a Docker socket.
- Keep Web FlagVault persistence and add fixed User/Root seed files with correct ownership and modes.
- Preserve the 0.1.0 manifest. Add a 1.0.0 manifest with Web, User and Root values.

## Challenge structure

- `principal-jwt-auth` — Web Flag; JWE-wrapped raw JSON Claims and missing inner signature validation.
- `principal-ssh-foothold` — User Flag; administrator credential disclosure and SSH password reuse.
- `principal-ssh-ca-root` — Root Flag; deployers group, CA private-key exposure and SSH certificate authentication.

Flag count is determined by distinct learning boundaries. Do not force an artificial two-Flag limit or add a Flag to every minor action.

## Acceptance gates

1. Docker build, service health and restricted capabilities.
2. Normal public/login/profile/directory/settings flows.
3. Exact raw-claims JWE player path on vulnerable 6.0.3.
4. Same exact raw-claims JWE rejected on patched 6.3.3.
5. Web Flag retrieved only through administrator settings.
6. Real SSH login as `svc-deploy` using the exposed credential.
7. User Flag readable by `svc-deploy`, Root Flag denied.
8. CA and sshd configuration ownership/modes match the intended group exposure.
9. Independent attacker copies the real CA key, signs a root certificate and retrieves Root Flag through OpenSSH.
10. Restart persistence, all release seed/manifest/Challenge equality, generated writeup checks and Web coverage checks.

All acceptance gates passed on the final PR head, PR #258 is merged, and the main-branch GHCR publication succeeded. Worker deployment is explicitly out of scope.
