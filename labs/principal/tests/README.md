# Principal acceptance tests

- `validate_release.py` checks that the immutable 1.0.0 manifest, all three image seeds and all three Challenge answers match.
- `acceptance.py` uses an independent HTTP client and only the public RSA JWK. It constructs the original compact `alg=none` PlainJWT with an empty signature segment, then wraps that complete JWT string as a JWE using `RSA-OAEP-256` and `A256GCM`; normal portal-issued tokens use `A128GCM`. It does not encrypt raw JSON Claims directly.
- The vulnerable build must accept that exact JWE-wrapped PlainJWT through the genuine pac4j-jwt 6.0.3 `JwtAuthenticator`; the patched 6.3.3 build must reject the identical request.
- The normal portal checks cover public routes, announcements, analyst and manager login, role boundaries, directory scoping, profile updates and persistence.
- On the vulnerable build, the independent player then verifies the administrator-only Web Flag and the SSH credential disclosure. It connects to the real OpenSSH service as `svc-deploy`, reads the User Flag, and confirms the account cannot read the Root Flag.
- The player enumerates the real `deployers` group, reads the RSA 4096-bit SSH CA private key and sshd policy using the account's actual filesystem permissions, signs a root-principal certificate with local OpenSSH tools, and authenticates to root through the target's real sshd to retrieve the Root Flag.
- The SSH CA and root-certificate path is exercised before and after container restart. The Web FlagVault is also checked for seed removal and H2 rehydration.
- The acceptance client never mounts or reads target Flag seed files. Expected values are read from the checked-out release manifest; target-side values are retrieved only through their intended player paths.
