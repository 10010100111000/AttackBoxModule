# SpeedNet source lock

**Source:** HTB SpeedNet (Web)
**Reconstruction status:** public behavior researched; stack pinned; implementation pending
**Branch:** lab/htb-speednet

## Source availability

No complete public repository containing the original SpeedNet application, backend, frontend source, database seed, or Docker image was found.

The public repositories discovered for the name SpeedNet were checked and rejected where unrelated:
- https://github.com/Rolipxndx/speednet-isp — React/Vite + Supabase ISP management panel; no matching GraphQL API or challenge behavior.
- https://github.com/djnugent/SpeedNet — unrelated video speed-estimation neural network.
- https://github.com/artin122221/speednet-api — unrelated VPN/configuration panel.
- https://github.com/enggsuraj/speednet — no matching evidence.

Do not adopt these repositories as the target source.

## Public behavioral references

Primary reconstruction references:
- https://ilias1988.me/writeups/hackthebox/challenges/web/speednet/
  - Detailed November 2026 solve; explicitly says no downloadable source package was used. Documents Vite bundle discovery, full GraphQL contract, profile BOLA, reset behavior, JSON-array batching and raw JWT Authorization header.
- https://github.com/chatziiola/chatziiola.github.io/blob/main/content/posts/20261114_htb-web-speednet.org
  - Detailed HTTP request/response transcripts, profile data, schema, reset flow, and 2FA token behavior.
- https://github.com/Ben-Ammar-Sabri/pentest-labs-writeups/blob/main/ctf_web/SpeedNet/writeup.md
  - Full GraphQL operation inventory, argument signatures, reset flow, email format, and JSON-array batching behavior.
- https://github.com/Ciyah/CTFChall-Writeups/tree/main/HTB%20Challenges/SpeedNet
  - challInfo.md and solve.py; confirms the user-to-admin profile lookup, developer reset mutation, four-digit OTP and invoice-history flag location.
- https://github.com/TeTo-O/teto-o.github.io/blob/main/src/content/blog/SpeedNet-writeup.mdx
  - ProfileInput shape and an alternate account recovery narrative. Its claimed 2FA-disable path is not corroborated by the latest detailed solve.
- https://github.com/Mgh-Zakariae/Mgh-Zakariae.github.io/blob/main/posts/SpeedNet.md
  - Independent alias-batching example and 2FA lifetime observations.
- https://github.com/sahandbabali/Hack-The-Box---SpeedNet
  - OTP script only; not application source. Its six-digit range conflicts with independently corroborated four-digit OTP and must not be used as implementation evidence.
- https://dudenation.github.io/posts/hack-the-system-bug-bounty-ctf/
  - 2025 Hack The System event write-up, including the original SpeedNet challenge description and invoice-history solve narrative.

## Confirmed application contract

### Public surfaces
- ISP customer portal at /.
- GraphQL endpoint at /graphql.
- Test mail viewer at /emails/, with the advertised mailbox test@email.htb.
- Password reset page at /reset-password?token=....

### Queries
- userProfile(userId: Int!)
- currentInvoice
- invoiceHistory
- dataUsageStats

### Mutations
- register
- login
- updateProfile(input: ProfileInput!)
- forgotPassword(email: String!)
- devForgotPassword(email: String!)
- resetPassword(token: String!, newPassword: String!)
- verifyTwoFactor(token: String!, otp: String!)
- resendOTP

Exact return types and every field on invoice/usage objects are not fully captured. Define a coherent, page-driven schema and document reconstructed field names as implementation choices. Keep operation names and known argument signatures stable.

### Confirmed behavioral details
- Registration creates a normal user and returns an authenticated session.
- The frontend sends the JWT as the raw Authorization header value, without a Bearer prefix.
- userProfile accepts an arbitrary numeric user ID; an authenticated normal user can read the admin profile (BOLA/IDOR).
- Admin profile observed in public evidence: ID 1, admin@speednet.htb, Arnold Robin; 2FA enabled.
- devForgotPassword returns the password-reset token in its response for a supplied email and is callable without an Authorization header.
- forgotPassword follows the normal email flow and does not return the reset token directly.
- resetPassword consumes the reset token and a new password.
- Admin login with a password returns a 2FA_REQUIRED:<token> error when 2FA is enabled.
- The OTP is four decimal digits and expires after five minutes.
- A wrong OTP does not consume the pending login token in the observed test.
- JSON-array HTTP batching is explicitly demonstrated by public solver evidence; 200 independent operations per request is reported in the latest detailed solve.
- GraphQL alias batching is also demonstrated by independent public writeups. Array batching and alias batching are different protocol mechanisms and must have separate tests.
- The test mailbox is only the advertised test@email.htb inbox. It does not display arbitrary account mail.
- A captured OTP email example uses the wording "Your SpeedNet ISP authentication code is: ####".
- The successful final path obtains an admin JWT and queries currentInvoice/invoiceHistory. The latest detailed solver says it queried both and found the Flag in invoice data, but its retained terminal output does not preserve the exact JSON field. A community write-up identifies invoice number; do not hardcode an unverified field name.

## Original technology: confirmed vs unknown

### Confirmed
- Vite was used to build the browser-side JavaScript bundle.
- GraphQL is the application API.
- The API supports introspection, GraphQL aliases and JSON-array HTTP batching.

### Not confirmed
- No public evidence identifies React, Vue, Svelte or another frontend framework.
- No public evidence identifies Node.js, Python, Java or another backend runtime.
- No public evidence identifies Apollo Server, GraphQL Yoga, Graphene or another GraphQL implementation.
- No public evidence identifies the original database engine or its version.
- No exact original Vite or package versions were recovered.

Do not write "the original uses Node/Apollo/Express/React/SQLite". The exact pinned stack is an independent reconstruction choice documented in STACK.md.

## Conflicting or incomplete evidence

1. **Final Flag field:** one community write-up reports an invoice number in invoiceHistory; the latest detailed solver confirms a Flag in invoice data but does not preserve the containing JSON field. Query currentInvoice and invoiceHistory in the reconstruction and verify the final field through the player solver; do not assert the field name before that test.
2. **2FA disable:** one 2025 write-up claims updateProfile can set twoFactorAuthEnabled to false. The latest detailed write-up inspected ProfileInput and notes it contains no userId/email and does not establish a successful admin 2FA change. Do not make disabling 2FA a required solve route.
3. **Batching:** JSON-array HTTP batching is observed in the latest detailed solve; GraphQL aliases are separately demonstrated. Keep both behaviors and tests distinct.
4. **Admin creation:** one write-up suspects the admin row is provisioned after the first registration. Other sources are insufficient to establish this. Choose a deterministic seed lifecycle for the reconstruction and document it as a reconstruction choice.
5. **Email viewer:** the test mailbox is a dedicated supplied service. The actual mail-capture product is not identified. Do not claim MailHog or Mailpit.
6. **Backend/framework:** no source, package manifest, framework banner, or reliable response-header fingerprint was found to identify the backend implementation.

## Reconstruction policy

- Rebuild the customer-facing ISP portal and its normal workflows, not a bare GraphQL vulnerability endpoint.
- Use a real GraphQL server and real persistent database.
- Use a real mail-capture flow or faithful local mailbox with actual generated messages.
- Keep the target to one Docker container and one application process unless testing demonstrates a concrete need for another service.
- Preserve public behavior and operation names; document implementation differences from the unavailable original.
- Use a short project-owned hostname; do not use *.htb.
- Do not copy a random same-name ISP repository.
- Keep the Web objective focused on administrator billing/invoice data. Do not add an artificial Linux privilege-escalation stage.
- Build tests around ordinary ISP business flows as well as the vulnerability chain.
- The exact reconstruction stack and package versions are in STACK.md and package.json.

## Next implementation tasks

1. Recover the remaining ProfileInput, Invoice and DataUsageStats response fields from complete public transcripts where possible.
2. Implement the pinned Express/Apollo GraphQL service and prove introspection, aliases and JSON-array batching with tests.
3. Implement ISP customer pages and persistence before vulnerability-specific resolver behavior.
4. Implement the local test mailbox and real generated messages.
5. Add independent player-path E2E tests for registration, profile BOLA, dev reset, password reset, 2FA and invoice Flag retrieval.
