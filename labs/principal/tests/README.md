# Principal acceptance tests

- `validate_release.py` checks that the immutable release manifest, image seed and Challenge answer match.
- `acceptance.py` uses a separate HTTP client and a public-key-only JWKS response. It verifies normal user/manager behavior, then creates the CVE's JWE whose plaintext is raw JSON claims and checks the real application authorization result.
- The public login page reads the same JWKS endpoint for its identity-key status; the independent test verifies the public endpoint and the `X-Powered-By` component-version fingerprint.
- `persistence.py` verifies that the account, a user profile update and announcement data survive an application restart. SQL seed statements are insert-if-missing so normal user changes are not overwritten during restart.
- The same acceptance test runs against the vulnerable target (`PAC4J_EXPECT_VULNERABLE=1`) and the patched control (`PAC4J_EXPECT_VULNERABLE=0`).

The acceptance client reads the expected answer from the checked-out release manifest. It does not mount or read the target Flag file; the target-side value is only obtained through the normal administrator-only API response.

- The Flag seed is imported into the private H2 `application_secrets` table on first startup and unlinked from the container filesystem. On restart, `FlagVault` rehydrates from that private record; CI checks the seed path remains absent and re-runs the independent administrator Flag retrieval after restart.
- The profile-update assertion is idempotent so the full acceptance test can run both before and after restart without changing the expected profile state.
