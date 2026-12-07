# HTB Principal — full-chain completion plan

## Current acceptance status

The full three-Flag player path, desktop Chromium smoke, restart replay and pac4j-jwt 6.3.3 patched control passed in [CI #47930061737](https://github.com/10010100111000/AttackBoxModule/actions/runs/47930061737) on commit `726c966b2c63c63217fa115d5a21a01b42d18bea`. CI measured a 362,943,467-byte image, 8-second startup, 139.7 MiB idle memory and 31 PIDs under the configured resource limits. The extension is ready for one consolidated PR; the historical main/GHCR image remains Web-only until that PR is merged and the release workflow publishes the new image.

## Target fidelity

This branch completes the already merged Web reconstruction into one Linux Docker target with a real OpenSSH daemon. The target is an independent reconstruction from public observations, not the original HTB image or private source.

Primary references:
- https://0xdf.gitlab.io/2026/03/30/htb-principal.html
- https://blog.thepentesting.ninja/htb-principal
- https://nvd.nist.gov/vuln/detail/CVE-2026-29000
- https://www.pac4j.org/blog/security-advisory-pac4j-jwt-jwtauthenticator.html

## Player path and Flags

| Stage | Real boundary | Flag |
|---|---|---|
| Web | Public JWKS -> RSA-OAEP-256/A256GCM JWE containing raw JSON claims -> real vulnerable pac4j-jwt JwtAuthenticator -> protected administrator API | Web |
| Credential disclosure | Admin user roster and settings disclose svc-deploy role, encryptionKey reused as OS password, and SSH CA path | Optional separate discovery flag only if it adds a meaningful objective; do not add a forced flag |
| SSH foothold | Real OpenSSH password authentication as svc-deploy using the leaked value | User |
| Root | svc-deploy belongs to deployers and can read the real SSH user CA private key; sshd trusts its public key via TrustedUserCAKeys; sign a short-lived cert with principal root | Root |

## Implementation constraints

- One target image/container; Java web service and OpenSSH are real processes.
- Do not fake SSH, shell sessions, certificate validation, JWT parsing, or Flag responses.
- Keep pac4j-jwt 6.0.3 as the vulnerable target dependency and use 6.3.3 only as a patched regression control.
- Keep the player PoC aligned with the independently verified CVE reproducer: encrypt a raw JSON claims object as the JWE plaintext; do not wrap a compact PlainJWT inside it.
- Generate a unique OpenSSH CA keypair on first container start (not during image build); preserve it across restarts. The private key must be root:deployers mode 0640; the public key is trusted by sshd.
- svc-deploy is a real OS account in deployers; its OS password matches the leaked encryptionKey. User and Root Flags are actual files with restrictive ownership/modes.
- Root login is prohibited by password and accepted only through a certificate signed by the trusted CA.
- Use immutable release manifests and distinct Challenge answer mappings. Flag count follows meaningful attack stages, not a fixed quota.

## Acceptance gates

1. Vulnerable 6.0.3 player client uses the public JWKS key to encrypt raw JSON claims in a JWE; it retrieves the exact protected Web Flag.
2. Same JWE is rejected by 6.3.3.
3. Admin API exposes realistic user roster and infrastructure/security settings, including the reused credential and CA path.
4. Independent player connects over TCP/22 to svc-deploy with the leaked password and reads the exact User Flag.
5. svc-deploy cannot read Root Flag directly; it can read the CA private key due to deployers group membership.
6. Player generates a new keypair, signs its public key for principal root with the CA, and SSHes as root; it reads the exact Root Flag.
7. Verify non-root Java process, sshd configuration, service health, restart behavior, resource limits, Flag manifest/seeds/Challenge answers, and no direct Web Flag endpoint.
8. Desktop Chromium browser smoke and full player-path E2E are required before a single consolidated PR. The current automated browser and player-path gates passed in CI #47927972017; no new GHCR tag is published by this branch.
