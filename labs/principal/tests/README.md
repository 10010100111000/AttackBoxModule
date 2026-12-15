# Principal acceptance tests

- `validate_release.py` checks that the immutable 1.0.0 manifest, all three image seeds and all three Challenge answers match.
- `acceptance.py` uses an independent HTTP client and only the public RSA JWK. It creates an unsigned compact PlainJWT (`alg: none`) containing the expected claims, then encrypts that serialized PlainJWT as the outer JWE plaintext using `RSA-OAEP-256` and `A128GCM` and the published `kid: enc-key-1` header. Normal portal-issued tokens use `A128GCM`.
- The vulnerable build must accept that exact PlainJWT-in-JWE through the genuine pac4j-jwt 6.0.3 `JwtAuthenticator`; the patched 6.3.3 build must reject the identical request.
- The normal portal checks cover public routes, announcements, analyst and manager login, role boundaries, directory scoping, profile updates and persistence.
- On the vulnerable build, the independent player then verifies the administrator-only Web Flag and the SSH credential disclosure. It connects to the real OpenSSH service as `svc-deploy`, reads the User Flag, and confirms the account cannot read the Root Flag.
- The player enumerates the real `deployers` group, reads the RSA 4096-bit SSH CA private key and sshd policy using the account's actual filesystem permissions, signs a root-principal certificate with local OpenSSH tools, and authenticates to root through the target's real sshd to retrieve the Root Flag.
- The SSH CA and root-certificate path is exercised before and after container restart. The Web FlagVault is also checked for seed removal and H2 rehydration.
- The player workflow runs `PRINCIPAL_MODE=web|user|root` against separate clean target instances; Web stops after the Web Flag, User repeats the Web path and stops after the User Flag, and Root repeats both earlier stages before retrieving the Root Flag. The acceptance client never mounts or reads target Flag seed files. Expected values are read from the checked-out release manifest; target-side values are retrieved only through their intended player paths.

- `browser_smoke.py` uses desktop Chromium to verify public navigation, analyst and manager workflows, profile persistence, department-scoped directory behavior, and the expected analyst 403 responses. It ignores only the expected 403 responses from `/api/users` and `/api/settings`; unexpected HTTP failures and uncaught browser errors fail the job.
