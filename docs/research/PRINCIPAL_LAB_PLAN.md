# HTB Principal — Lab production plan

## Status

- Research and implementation branch: `lab/htb-principal`
- Base: `main` at `eab2695d58f1520b3e28f1e6eb8ee40b9fa81700`
- Current state: Java application, normal Web business, versioned Flag release, Challenge, master writeup and independent acceptance harness are implemented. Vulnerable 6.0.3 player path, protected Flag retrieval, restart persistence and patched 6.3.3 rejection passed in CI run 47890188111; the independent attacker also repeats the exact protected Flag retrieval after restart.
- Scope: one Linux Docker target; Web-focused authentication objective. No SSH or Linux privilege escalation is included.

## Selection rationale

Principal fills a gap in JWT claim-validation behavior. The intended objective is not HS/RS algorithm confusion and not a conventional `alg=none` compact JWT. The relevant pac4j behavior is that an RSA-encrypted JWE containing raw JSON claims can be accepted without a valid inner JWS signature in the affected authenticator path.

The Lab validates `jwt.claim-validation` and the newly defined `jwt.nested-signature-validation` skill. It deliberately does not claim `jwt.none-alg`: the tested exploit places raw JSON claims directly inside the JWE plaintext, rather than sending a conventional compact unsecured JWT with an `alg=none` header. It also does not cover `jwt.algorithm-confusion`, `jwt.weak-secret`, `jwt.kid-injection` or `jwt.jwk-jku`.

## Source-first evidence

1. HTB machine: https://www.hackthebox.com/machines/principal
2. Public technical walkthrough: https://0xdf.gitlab.io/2026/03/30/htb-principal.html
3. pac4j security advisory: https://www.pac4j.org/blog/security-advisory-pac4j-jwt-jwtauthenticator.html
4. GitHub Advisory: https://github.com/advisories/GHSA-pm7g-w2cf-q238
5. NVD: https://nvd.nist.gov/vuln/detail/CVE-2026-29000
6. Public vulnerable-versus-patched reproducer: https://github.com/rootdirective-sec/CVE-2026-29000-Lab

The reproducer is a library-level test harness, not a web application. Its vulnerable case constructs a JWE whose plaintext is a raw JSON claims object, with attacker-controlled subject and roles. It reports acceptance on pac4j-jwt 6.0.3 and 6.0.4.1, and rejection on 6.3.3. The target implementation uses the same raw-claims JWE structure, not a serialized PlainJWT as the JWE plaintext.

The version evidence still has a documented discrepancy: the HTB fingerprint and public reproducer identify 6.0.3 as vulnerable; the GitHub Advisory's Maven range starts at 6.0.4.1, while NVD describes the broader pre-6.3.3 range. The Lab pins the HTB-observed 6.0.3 and must prove it with the independent player-path test. The 6.3.3 build is the patched regression control.

The original HTB application source has not been located in the reviewed public material. The UI and ordinary business logic are reconstructed from public observations. The authentication flaw must remain the genuine upstream pac4j-jwt implementation; do not claim byte-for-byte restoration of the original application.

## Implemented application

The current branch contains a Java 17 / Spring Boot 3.4.3 / Jetty application with:

- Public landing page, About and Help pages.
- Normal login and signed/encrypted bearer-token issuance.
- Employee directory search and department-scoped manager access.
- Authenticated profile read/update backed by H2.
- Public platform announcements backed by H2.
- Administrator-only security settings and audit records.
- Public RSA JWKS endpoint exposing public key material only.
- A TTP-specific audit record containing the Web Flag, available only through the ordinary administrator-only settings API.

The application uses `pac4j-jwt 6.0.3` in its vulnerable build. The independent acceptance harness also builds the same application against 6.3.3 to ensure that the identical forged JWE is rejected by the patched library.

## Learning objective and Flag

- Validated skills: `jwt.claim-validation` and `jwt.nested-signature-validation`.
- Attack boundary: the real `JwtAuthenticator` decrypts an RSA JWE; its plaintext is raw claims JSON rather than a signed inner JWS. The vulnerable path does not require the missing inner signature before creating the user profile.
- Flag location: an administrator-only identity security audit record returned by `GET /api/settings` after the application has accepted the administrator identity.
- The Flag is absent from public assets, the public JWKS, unauthenticated API responses and direct Flag routes.
- Initial release: one Web Flag and one focused Challenge. No SSH or Root Flag.

## Engineering and acceptance plan

1. Keep the actual pac4j-jwt artifact pinned; do not replace it with a custom parser.
2. Run the same player-side acceptance against 6.0.3 and 6.3.3.
3. Verify public pages, login, role boundaries, directory search, profile update, announcements and the protected audit record.
4. Validate the immutable Flag manifest, image seed and Challenge answer.
5. Run Docker build, health, resource-limit and independent player-path tests.
6. Write the Lab master writeup from the final verified implementation and generate the Challenge writeup from it.
7. Update `catalog/web-curriculum.json` with only the two demonstrated skills: `jwt.claim-validation` and `jwt.nested-signature-validation`.

## Current acceptance status

| Test | Required result | Status |
|---|---|---|
| Public pages and static assets | Load successfully | Implemented; CI previously passed |
| Legitimate user and manager login | Normal signed/encrypted token accepted | CI previously passed |
| User/admin role boundaries | User denied restricted APIs | CI previously passed |
| Employee search and profile update | Real H2-backed data | CI previously passed |
| Vulnerable 6.0.3 raw-claims JWE path | Forged administrator accepted | PASS — independent client used the public RSA JWK and the real pac4j-jwt path |
| Patched 6.3.3 control | Same forged token rejected | PASS — identical JWE rejected |
| Player-side protected Flag retrieval | Exact versioned Flag via normal route | PASS — administrator-only `GET /api/settings` returned the exact release Flag |
| No direct Flag endpoint | 404 | PASS |
| Container health and resource limits | Pass | PASS — 512 MiB, 2 CPU, 128 PIDs, no-new-privileges and all capabilities dropped |
| Flag seed removal and DB rehydration | Seed absent after startup and restart; FlagVault restored from private H2 record | PASS — seed path absent and post-restart player-side Flag retrieval returned the exact release answer |

## Fidelity and safety boundaries

- The vulnerability must come from the upstream pac4j-jwt implementation; no simulated CVE, hard-coded payload response, fake JWT parser, or test bypass.
- The Lab container does not expose the Docker socket, host filesystem, host D-Bus, privileged mode, host networking or host-level capabilities.
- A successful result proves the target application's authentication/authorization boundary only. It does not imply Worker-host compromise.
- The single-stage Web player path has passed. This proves only the target application's authentication/authorization boundary, not host compromise, Worker deployment or byte-for-byte restoration of the original HTB application.
