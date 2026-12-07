# Principal — JWT/JWE authentication bypass

## Status

- Lab: `principal`
- Target: one Linux Docker container
- Challenge: `challenges/principal-jwt-auth/Access Review.md`
- Scope: one Web Flag; no SSH, host access or Linux root stage
- Current branch CI: passed on commit `f56de3de7405f19989a98103f50605b9454d4c4b`
- Latest acceptance: https://github.com/10010100111000/AttackBoxModule/actions/runs/47890188111
- Runtime deployment / Worker acceptance: not in scope

## Source provenance

| Layer | Source / version | Use and boundary |
|---|---|---|
| Original target behavior | HTB Principal public page and 0xdf write-up | Observable route, product and attack-chain reference; original app source not located |
| Vulnerable authentication | `org.pac4j:pac4j-jwt:6.0.3` | Real upstream library, not reimplemented |
| Patched control | `org.pac4j:pac4j-jwt:6.3.3` | Same target source built against fixed library for regression control |
| Application framework | Spring Boot 3.4.3 / Java 17 / Jetty | TTP reconstruction, not claimed as the original HTB stack |
| Database | H2 JDBC | Real persisted employee, profile, settings and announcement records |
| JWT/JWE crypto | Nimbus JOSE + JWT transitively supplied by pac4j | Used by the real pac4j implementation and independent attacker |

References:
- https://www.hackthebox.com/machines/principal
- https://0xdf.gitlab.io/2026/03/30/htb-principal.html
- https://www.pac4j.org/blog/security-advisory-pac4j-jwt-jwtauthenticator.html
- https://github.com/advisories/GHSA-pm7g-w2cf-q238
- https://nvd.nist.gov/vuln/detail/CVE-2026-29000
- https://github.com/rootdirective-sec/CVE-2026-29000-Lab

The original HTB application source has not been located. The UI, employee portal business logic and database schema are reconstructed for TryToPwn. The vulnerable component remains the genuine upstream pac4j-jwt library.

## Vulnerability and version note

CVE-2026-29000 affects the pac4j `JwtAuthenticator` encrypted-token validation path. A JWE can be encrypted to the application's RSA public key, while its plaintext is a raw claims JSON object rather than a signed inner JWS. The vulnerable path can decrypt the JWE, fail to obtain a `SignedJWT`, and skip the expected signature verification branch. The resulting profile may contain attacker-controlled subject and role claims. The public CVE description often calls this a JWE-wrapped PlainJWT; this Lab preserves the exact raw-claims JWE structure used by the independent PoC and does not claim it is a serialized compact PlainJWT.

Version evidence has a documented discrepancy:

- HTB Principal is fingerprinted as pac4j-jwt 6.0.3 in the public write-up.
- NVD describes affected 6.x versions as prior to 6.3.3.
- The reviewed GitHub Advisory lists the Maven 6.x affected range as `>=6.0.4.1, <6.3.3`.
- The independent public PoC repository reports vulnerable behavior on 6.0.3 and 6.0.4.1, and rejection on 6.3.3.

This Lab keeps the HTB-observed 6.0.3 and only treats it as vulnerable because its own player-side test actually demonstrates the forged token being accepted and retrieving the protected Flag. The 6.3.3 control rejects the same forged token. Do not generalize this single-version result to every pac4j release.

## Curriculum mapping

This Lab validates two specific skills:

- `jwt.claim-validation`: identity and role claims must not be trusted without cryptographic validation.
- `jwt.nested-signature-validation`: decrypting a JWE does not remove the requirement to validate the inner signed-token boundary.

It does **not** teach the conventional compact `alg=none` attack, HS/RS algorithm confusion, weak-secret cracking, `kid` injection or JWK/JKU trust-anchor abuse.

## Normal application behavior

The target provides a small internal employee portal:

- Public home, About and Help pages.
- Login/logout and authenticated dashboard.
- Employee directory with manager/admin access and department search.
- Personal profile read/update with persisted changes.
- Administrator settings and a protected security audit record.
- Announcements backed by H2 records.
- Public JWKS endpoint exposing only the RSA public encryption key.

The portal uses real database-backed business data. Role enforcement is applied to the API routes. An ordinary analyst can access and update their own profile, but receives 403 for the restricted employee directory and administrator settings.

## Route and normal-flow acceptance

| Entry | Route | Expected behavior | Latest CI |
|---|---|---|---|
| Public home | `/` | Portal landing page | PASS |
| About / Help | `/about`, `/help` | Informational pages | PASS |
| Login | `/login` | Login form and identity-key discovery | PASS |
| Announcements | `GET /api/announcements` | Returns seeded records | PASS |
| Authentication | `POST /api/auth/login` | Issues normal Bearer token | PASS |
| Dashboard | `GET /api/dashboard` | Authenticated role-specific dashboard | PASS |
| Profile | `GET/PUT /api/profile` | Read/update current user's profile | PASS |
| Employee directory | `GET /api/users` | Manager/admin only; supports search | PASS |
| Settings | `GET /api/settings` | Administrator only | PASS for admin; analyst receives 403 |
| Public key | `GET /api/auth/jwks` | RSA public key only | PASS |
| Health | `GET /health` | Health response | PASS |

## Flag contract

Release `0.1.0` contains one fixed Web Flag. It is seeded from `flags/web.txt`, recorded in `flags/releases/0.1.0.json`, and synchronized with the Challenge `quiz.answer`.

The Flag is returned only as part of the protected administrator security-audit record at `GET /api/settings`. On first startup, the application imports the versioned seed into a private `application_secrets` database record, loads it into the in-memory FlagVault, and removes the seed file. On subsequent starts, the vault is rehydrated from the private database record; the seed path remains absent. It is not exposed by a dedicated Flag route, static file route, public announcement or unauthenticated endpoint.

The container runs as non-root UID 10001. The application JAR and Flag seed are root-owned and read-only to the runtime user. The seed directory is private to the application account so the application can unlink the seed after importing it. CI checks that the seed path remains absent after initial startup and restart. The database uses a persistent file under `/var/lib/principal`.

## Independent player-path verification

The latest Principal acceptance workflow verifies:

1. Public pages, announcements and JWKS discovery.
2. A normal analyst login and dashboard.
3. Analyst denial from administrator settings and employee directory.
4. Profile modification and persisted reread.
5. Manager directory search constrained to Operations.
6. The attacker retrieves the public RSA JWK and constructs a JWE whose plaintext is raw attacker-controlled claims JSON.
7. The real vulnerable pac4j-jwt 6.0.3 path accepts the forged admin identity; the protected settings route returns the exact release Flag.
8. The same attack is rejected when the same source tree is built against pac4j-jwt 6.3.3.
9. No direct `/api/flag`, `/flag` or `/web.txt` route exists.
10. Business data persists after container restart; the independent attacker repeats the protected Flag retrieval after the FlagVault has rehydrated from the private H2 record.

Latest workflow: https://github.com/10010100111000/AttackBoxModule/actions/runs/47890188111

The workflow runs both the vulnerable and patched builds with memory/CPU/PID limits, `no-new-privileges` and all Linux capabilities dropped. This proves the target application authentication boundary only; it does not imply Worker-host compromise.

## Build and local run

```bash
docker build --pull --build-arg PAC4J_VERSION=6.0.3 -t ttp-principal:local -f labs/principal/Dockerfile labs/principal
docker run -d --name principal-lab --memory 512m --cpus 2 --pids-limit 128 --security-opt no-new-privileges --cap-drop ALL -p 127.0.0.1:8080:8080 -v principal-data:/var/lib/principal ttp-principal:local
docker inspect -f '{{.State.Health.Status}}' principal-lab
```

To verify the patched control, build with `--build-arg PAC4J_VERSION=6.3.3`. The public acceptance workflow is the source of truth for the current verified results.

## Published image

- Latest: `ghcr.io/10010100111000/attackbox-labs:principal-latest`
- Immutable: `ghcr.io/10010100111000/attackbox-labs:principal-sha-015577c250e6`
- Publication evidence: https://github.com/10010100111000/AttackBoxModule/actions/runs/47894801649

## Limitations

- The original HTB web application source is not available in the reviewed evidence; the UI and business logic are independent reconstructions.
- The target's Java/Spring stack is a TTP implementation choice; the vulnerability is supplied by the genuine pac4j-jwt dependency.
- The exact affected-version metadata discrepancy is documented above and is not silently resolved.
- Manual human browser review has not been recorded.
- No SSH credential-reuse or Linux privilege-escalation stage is implemented.
