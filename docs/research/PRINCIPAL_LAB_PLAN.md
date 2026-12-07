# HTB Principal — full-chain Lab production plan

## Current decision

The earlier PR #252 is retained as a Web-only historical release. It is not the completed HTB Principal machine. The user approved continuing the implementation as a full single-target Linux machine with as many Flag stages as the genuine attack chain justifies.

- Active branch: `lab/htb-principal-full-chain`
- Base: latest `main` at `39efc8b7c7f36e82bc3460bf4a0f36bedec10f9b`
- Current work: exact PlainJWT regression, real OpenSSH foothold, SSH CA root path, three Flags and three Challenges.
- No PR, merge or new image publication until full E2E and release consistency pass.

## Source-first attack chain

Public HTB synopsis and technical walkthroughs establish this path:

1. **Web administrator** — discover `pac4j-jwt/6.0.3` and `/api/auth/jwks`; construct a compact unsigned PlainJWT (`alg=none`, empty signature segment), wrap the entire PlainJWT in a JWE using the public RSA key, `RSA-OAEP-256` and `A256GCM`; obtain administrator API access.
2. **SSH user** — enumerate the employee directory and settings; discover the `svc-deploy` service account and the `encryptionKey` value reused as its system password; authenticate through real OpenSSH and retrieve User Flag.
3. **SSH CA root** — discover `deployers` group membership and group-readable `/opt/principal/ssh/ca`; inspect `TrustedUserCAKeys`, `PermitRootLogin prohibit-password` and the absence of an explicit `AuthorizedPrincipalsFile`; sign a certificate for principal `root` and authenticate over OpenSSH.

References:
- HTB: https://www.hackthebox.com/machines/principal
- 0xdf: https://0xdf.gitlab.io/2026/03/30/htb-principal.html
- NVD: https://nvd.nist.gov/vuln/detail/CVE-2026-29000
- pac4j advisory: https://www.pac4j.org/blog/security-advisory-pac4j-jwt-jwtauthenticator.html
- Independent library PoC: https://github.com/rootdirective-sec/CVE-2026-29000-Lab

## Important correction to the earlier Web-only implementation

The previous player test encrypted raw JSON Claims directly as the JWE plaintext. That is not the original HTB exploit shape. The original path uses a compact unsigned PlainJWT as the JWE plaintext:

```text
base64url({"alg":"none"}).base64url(claims).
```

The outer JWE uses `RSA-OAEP-256` and `A256GCM`, matching the public HTB PoC. The normal application token issuer uses `A128GCM`. The claims must match the application's schema, including a single-string `role` and `iss=principal-platform`. The full E2E now needs to prove that exact token is accepted by 6.0.3 and rejected by 6.3.3.

## Implementation boundaries

- Keep the current Java/Spring Boot/Jetty/H2 employee portal reconstruction and genuine upstream pac4j dependency.
- Keep the public pages, login, dashboard, profile, directory and settings API functional.
- Add a real `svc-deploy` Linux user, password authentication through OpenSSH, and the original credential-reuse relationship.
- Add a real `deployers` group, an RSA 4096-bit OpenSSH user CA private/public key pair, group-readable CA material and the original sshd trust configuration (`UsePAM yes`, `TrustedUserCAKeys`, `PermitRootLogin prohibit-password`).
- Run the Java application as an unprivileged `principal` account. Start sshd as root in the same container. Do not use privileged mode or a Docker socket.
- Keep Web FlagVault persistence and add fixed User/Root seed files with correct ownership and modes.
- Preserve the 0.1.0 manifest. Add a 1.0.0 manifest with Web, User and Root values.

## Challenge structure

- `principal-jwt-auth` — Web Flag; JWT/JWE and PlainJWT validation.
- `principal-ssh-foothold` — User Flag; administrator credential disclosure and SSH password reuse.
- `principal-ssh-ca-root` — Root Flag; deployers group, CA private-key exposure and SSH certificate authentication.

Flag count is determined by distinct learning boundaries. Do not force an artificial two-Flag limit or add a Flag to every minor action.

## Acceptance gates

1. Docker build, service health and restricted capabilities.
2. Normal public/login/profile/directory/settings flows.
3. Exact PlainJWT/JWE player path on vulnerable 6.0.3.
4. Same exact forged token rejected on patched 6.3.3.
5. Web Flag retrieved only through administrator settings.
6. Real SSH login as `svc-deploy` using the exposed credential.
7. User Flag readable by `svc-deploy`, Root Flag denied.
8. CA and sshd configuration ownership/modes match the intended group exposure.
9. Independent attacker copies the real CA key, signs a root certificate and retrieves Root Flag through OpenSSH.
10. Restart persistence, all release seed/manifest/Challenge equality, generated writeup checks and Web coverage checks.

Only after all gates pass should one consolidated PR be created. Worker deployment is explicitly out of scope.
