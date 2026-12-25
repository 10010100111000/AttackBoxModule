# SpeedNet source lock

**Source:** HTB SpeedNet (Web)
**Reconstruction status:** source research complete; implementation not started
**Branch:** `lab/htb-speednet`

## Source availability

No complete public repository containing the original SpeedNet application, backend, frontend, database seed, or Docker image was found.

The public repositories discovered for the name "SpeedNet" were checked and rejected where unrelated:
- `Rolipxndx/speednet-isp`: React/Vite + Supabase ISP management panel; no matching GraphQL API or challenge behavior.
- `djnugent/SpeedNet`: unrelated video speed-estimation neural network.
- `artin122221/speednet-api`: unrelated VPN/configuration panel.
- `enggsuraj/speednet`: no matching evidence.

Do not adopt these repositories as the target source.

## Public behavioral references

Primary reconstruction references:
- https://github.com/chatziiola/chatziiola.github.io/blob/main/content/posts/20261114_htb-web-speednet.org
  - Detailed HTTP request/response transcripts, profile data, schema, reset flow, and 2FA token behavior.
- https://github.com/Ben-Ammar-Sabri/pentest-labs-writeups/blob/main/ctf_web/SpeedNet/writeup.md
  - Full GraphQL operation inventory, argument signatures, reset flow, email format, and JSON-array batching behavior.
- https://github.com/Ciyah/CTFChall-Writeups/tree/main/HTB%20Challenges/SpeedNet
  - `challInfo.md` and `solve.py`; confirms the user-to-admin profile lookup, dev reset mutation, four-digit OTP and invoice-history flag location.
- https://github.com/TeTo-O/teto-o.github.io/blob/main/src/content/blog/SpeedNet-writeup.mdx
  - ProfileInput shape and alternate account recovery narrative; includes an unverified claim that admin can disable 2FA through updateProfile.
- https://github.com/Mgh-Zakariae/Mgh-Zakariae.github.io/blob/main/posts/SpeedNet.md
  - Independent alias-batching example and 2FA lifetime observations.
- https://github.com/sahandbabali/Hack-The-Box---SpeedNet
  - OTP script only; not application source. Its six-digit range conflicts with the independently corroborated four-digit OTP and must not be used as implementation evidence.

## Confirmed application contract

### Public surfaces
- ISP customer portal at `/`.
- GraphQL endpoint at `/graphql`.
- Test mail viewer at `/emails/`, with the advertised mailbox `test@email.htb`.
- Password reset page at `/reset-password?token=...`.

### Queries
- `userProfile(userId: Int!)`
- `currentInvoice`
- `invoiceHistory`
- `dataUsageStats`

### Mutations
- `register`
- `login`
- `updateProfile(input: ProfileInput!)`
- `forgotPassword(email: String!)`
- `devForgotPassword(email: String!)`
- `resetPassword(token: String!, newPassword: String!)`
- `verifyTwoFactor(token: String!, otp: String!)`
- `resendOTP`

Exact return types and every field on invoice/usage objects still need to be recovered from available writeup transcripts or reconstructed by a coherent schema; do not claim unknown fields are original facts.

### Confirmed behavioral details
- Registration creates a normal user and returns an authenticated session.
- The frontend sends the JWT as the raw `Authorization` header value, without a `Bearer ` prefix.
- `userProfile` accepts an arbitrary numeric user ID; a normal user can read the admin profile (BOLA/IDOR).
- Admin record observed in public evidence: ID 1, `admin@speednet.htb`, Arnold Robin; 2FA enabled.
- `devForgotPassword` returns the password-reset token in its response for a supplied email.
- `forgotPassword` returns a generic confirmation message.
- `resetPassword` consumes the reset token and a new password.
- Admin login with a password returns a `2FA_REQUIRED:<token>` error when 2FA is enabled.
- The OTP is four decimal digits and expires after five minutes.
- A wrong OTP does not consume the pending login token in the observed test.
- Public evidence demonstrates both GraphQL aliases and JSON-array request batching. These are separate protocol behaviors and must be tested independently.
- The test mail viewer exposes the advertised test mailbox. A captured OTP email example uses the subject/body wording "Your SpeedNet ISP authentication code is: ####".
- The final flag is associated with the administrator billing/invoice area. One writeup explicitly says `invoiceHistory` contains an invoice number holding the flag.

## Conflicting or incomplete evidence

1. **Final flag path:** one writeup reports an invoice number returned by `invoiceHistory`; another reports disabling 2FA through `updateProfile` and reading the Billing page. Treat invoice history as the stronger baseline because it is corroborated by the concise challenge notes. The 2FA-disable path remains an alternate behavior to investigate, not a mandatory chain step.
2. **Batching:** some reports use GraphQL aliases in one operation; others use a JSON array of independent operations. Support and test both only if the selected server library genuinely supports them.
3. **Admin creation:** one writeup suspects the admin row is provisioned after the first registration. Verify from multiple reports before deciding whether to seed it at startup or lazily.
4. **Framework:** Vite is evidenced for the frontend bundle. Backend framework/library is not conclusively identified. Do not assert Apollo Server, Express, Flask, Graphene, or another implementation without further evidence.
5. **Email viewer:** public evidence indicates a static advertised inbox address and notes it is not a general mailbox for arbitrary accounts. Keep the visible test mailbox behavior distinct from delivery to the admin mailbox.
6. **Profile update:** the `ProfileInput` example includes `twoFactorAuthEnabled`, but its ability to disable admin 2FA is supported by only one report. Preserve as an explicit hypothesis until tested against more independent evidence.

## Reconstruction policy

- Rebuild the customer-facing ISP portal and its normal workflows, not a bare GraphQL vulnerability endpoint.
- Use a real GraphQL server and real persistent database.
- Use a real mail-capture service or a faithful local mail viewer with actual generated messages.
- Keep the target to one Docker container unless a concrete service boundary requires otherwise.
- Preserve the public behavior and operation names; document implementation differences from the unavailable original.
- Use a short project-owned hostname; do not use `*.htb`.
- Do not copy a random same-name ISP repository.
- Keep the Web objective focused on admin billing/invoice data. Do not add an artificial Linux privilege-escalation stage to this Web-only source challenge.
- Build tests around ordinary ISP business flows as well as the vulnerability chain.

## Next implementation tasks

1. Extract the remaining `ProfileInput`, `Invoice`, and `DataUsageStats` response fields from the complete writeups.
2. Determine whether the backend's array batching and alias batching can both be reproduced using one chosen GraphQL implementation.
3. Choose and pin the smallest maintainable real GraphQL stack; record that it is a reconstruction choice, not recovered original technology.
4. Implement ISP customer pages and persistence before vulnerability-specific resolver behavior.
5. Implement the GraphQL schema/resolvers and email viewer.
6. Add independent player-path E2E tests for registration, profile BOLA, dev reset, password reset, 2FA, and invoice Flag retrieval.
