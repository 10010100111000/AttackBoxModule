# SpeedNet source lock

**Source:** HTB SpeedNet (Web)
**Reconstruction status:** reconstructed frontend/backend present; observed HTTP and GraphQL contract corrections staged; runtime acceptance pending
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
- https://github.com/varandaa/WriteUps-By-varanda/tree/main/HTB/Challs/Web/Speednet
  - Original Nginx 1.28.0 and Express response headers, login's nullable response and UNAUTHENTICATED code, InQL User field inventory and Plan/PlanStatus enum values.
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
- The 2FA verification page uses /2fa (confirmed in the November 2026 independent solve).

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
- Registration creates a normal user, returns an authenticated session and delivers a welcome email (observed in the fixed test inbox).
- The frontend sends the JWT as the raw Authorization header value, without a Bearer prefix.
- userProfile accepts an arbitrary numeric user ID; an authenticated normal user can read the admin profile (BOLA/IDOR).
- Admin profile observed in public evidence: ID 1, admin@speednet.htb, Arnold Robin; 2FA enabled.
- devForgotPassword returns the password-reset token in its response for a supplied email and is callable without an Authorization header.
- forgotPassword follows the normal email flow and does not return the reset token directly. Original requests for an unknown recipient return User not found.
- resetPassword consumes the reset token and a new password.
- Admin login with a password returns data.login=null plus a 2FA_REQUIRED:<token> error with extensions.code=UNAUTHENTICATED when 2FA is enabled.
- The OTP is four decimal digits and expires after five minutes. A public original screenshot shows the mail sender as noreply@speednet.htb.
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
- Express is confirmed by the response header; the original Node.js runtime and Express package versions are unknown.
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

## Current implementation checkpoint

The first reconstruction implementation is now present on `lab/htb-speednet`:
- `server/database.js`: SQLite schema, admin ID 1 seed, invoice/usage seed, reset-token/2FA/mail tables.
- `server/schema.js`: GraphQL operations, original User fields and Plan/PlanStatus enums, nullable login with UNAUTHENTICATED code, profile BOLA, developer reset mutation, password reset, four-digit OTP and invoice/usage resolvers.
- `server/app.js`: Express 5, Apollo Server 6, introspection, JSON-array batching, raw JWT Authorization context, request-level limiter, test mailbox and authenticated invoice CSV route.
- `src/client/`: Vite + vanilla TypeScript portal and GraphQL client.
- `Dockerfile`: one Nginx 1.28.0 container plus an unprivileged Express application process; SQLite persistence.
- `flags/releases/0.1.0.json`: versioned Web Flag seeded into the administrator invoice-number field.

## Preliminary G3.5 evidence map

| Area | Original evidence | Current implementation | Preliminary result |
|---|---|---|---|
| Identity | HTB SpeedNet, Web, Easy, retired; creator handle lordrukie; public trace metadata gives 2025-07-18 release | New independent lab slug speednet | Identity consistent; no original source repository |
| Entry/services | Nginx 1.28.0 header, Express header, browser portal, POST /graphql, helper /emails/ with test@email.htb | Nginx 1.28.0 proxies to Express; /graphql and /emails/ mailbox data | HTTP front/back servers match observed headers; original mail-catcher product unknown |
| Frontend | Vite-built bundle; public login/profile/Billing screenshots; Profile/Billing/Usage workflows | Vite + vanilla TypeScript reproduces those pages | Vite consistent; original UI framework/CSS package unknown |
| Normal business | register/login/forgotPassword, profile update, invoices/Billing and Usage in independent writeups | Real registration, login, profile, billing, usage and reset records in SQLite | Business paths implemented; full original field-level schema not recovered |
| Identity/data | Admin ID 1, admin@speednet.htb, Arnold Robin, West Land 123, 08718881012211, 2FA enabled; normal account observed as ID 2; User fields include username, dataUsage, nextBillingDate, plan, planStatus, trialEndDate | Seeded admin ID 1; first customer ID 2; profile enum fields and dataUsage resolver represented | Observed field names and enum values represented; scalar types and sample values remain reconstruction choices |
| Vulnerabilities | userProfile BOLA; unauthenticated devForgotPassword token disclosure; resetPassword; four-digit OTP, five-minute expiry, wrong OTP does not consume token; GraphQL batching | Corresponding resolvers and session state implemented; 8 HTTP requests / 7 seconds limiter | Mechanisms represented; exact original rate-limit threshold not established |
| Flag | Public Billing screenshot shows Flag in invoice-number column | Versioned Flag seeded as admin invoice_number | Placement matches public evidence |
| Original backend | Response headers confirm Nginx 1.28.0 and Express; no source, package manifest or database fingerprint found | Nginx 1.28.0 / Node 26 / Express 5 / Apollo 6 / GraphQL 17 / SQLite | Nginx exact and Express family match evidence; Node/Express versions, GraphQL library and database remain reconstruction choices |

## G3.5 blockers and explicit differences

G3.5 is **not PASS**. The following original facts remain unconfirmed:
1. Original Node.js runtime version, Express package version, GraphQL implementation and exact dependency versions.
2. Original database engine and complete schema (the public InQL screenshot now supplies part of User and the two enum definitions).
3. Full original register argument list, exact Invoice and UsageStats field types, and resendOTP argument signature.
4. Exact implementation and service boundary of the separate /emails/ mail-catcher.
5. Exact original HTTP rate-limit threshold and maximum accepted batch size.

The current implementation deliberately records these as reconstruction choices. In particular, the local SQLite mailbox, the 8-requests/7-seconds limiter, CSV invoice download route, sample invoices and UsageStats field names are not claimed to be original internals.

### Gate

- No formal attack-chain E2E has been run.
- No E2E CI has been triggered.
- The release manifest validator and normal-business API tests are present but have not been executed.
- Build, startup, healthcheck, seed and browser checks are still pending because this environment could not install dependencies or run the Docker build.
- Before G3.5 can pass, reopen independent public writeups/screenshots and verify every current page/API/seed behavior against them; keep unresolved original backend facts explicitly unconfirmed. Do not claim exact original-stack fidelity or publish the image until the required checks are complete.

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
