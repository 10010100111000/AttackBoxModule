# SpeedNet implementation design

**Branch:** lab/htb-speednet
**Status:** first backend, SQLite seed, GraphQL API, frontend wiring and Docker target committed; build/runtime checks and G3.5 remain pending
**Source boundary:** the original application repository was not found. This is an independent behavioral reconstruction from public evidence, not recovered original code. See SOURCE-LOCK.md and STACK.md.

## Product shape

Build a compact ISP customer portal matching the public evidence, with real daily workflows:
- Registration and login.
- Profile page with editable contact details and 2FA setting.
- Billing page with current invoice and invoice history.
- Usage page with monthly usage data.
- Forgot/reset password screens.
- A separate /emails/ inbox view for the fixed test mailbox test@email.htb.

Do not turn the application into a single GraphQL endpoint demo. Pages must use the same API and persistent records as the attack path.

## Pinned implementation base

The original framework and package versions are unknown. Use the exact direct dependency pins in package.json and the evidence/reconstruction distinction in STACK.md:
- Node.js 26.15.1, Debian Bookworm slim.
- Express 5.3.0.
- Apollo Server 6.0.1.
- @as-integrations/express5 2.0.0.
- GraphQL.js 17.1.0.
- Vite 8.4.6 + vanilla TypeScript 7.1.2.
- bcryptjs 3.0.3 + jsonwebtoken 9.0.3.
- better-sqlite3 13.2.0.

This is a modern reconstruction base, not a claim that HTB used these packages.

Apollo Server must be configured with introspection enabled and allowBatchedHttpRequests: true. Apollo Server 6 defaults JSON-array HTTP batching to disabled. GraphQL aliases remain supported by normal GraphQL execution.

## Runtime architecture

One Debian-based Docker target with Nginx 1.28.0 and one Node.js application process:
- Nginx 1.28.0 listens on port 80 and reverse-proxies to Express on loopback port 8080.
- Express serves the built Vite SPA and mounts Apollo Server at /graphql; its X-Powered-By header is retained.
- Express exposes /emails/ mailbox data at /emails/api/messages and a /healthz endpoint.
- SQLite persists users, invoices, usage, password-reset tokens, pending 2FA sessions and captured email messages.
- The GraphQL HTTP limiter counts HTTP requests (8 per 7-second window); it does not count individual operations inside GraphQL aliases or JSON-array batches.
- Nginx forwards Host, client IP and scheme headers; Express trusts only the loopback proxy.
- The administrator is seeded as user ID 1 with the public profile details and 2FA enabled. The first registered customer becomes user ID 2.

Do not add Nginx, a second application process, MailHog or Mailpit without new evidence or a concrete requirement. The original public evidence only requires one HTTP application surface and a separate /emails/ page; it does not identify the web server or mail-capture product.

## Data model

### User
- id (integer primary key)
- email (unique)
- password_hash
- first_name
- last_name
- address
- phone_number
- role (customer/admin)
- two_factor_auth_enabled
- created_at

### Invoice
- id, user_id, invoice_number, invoice_date, amount, status
- The administrator invoice history contains a row whose invoice_number is the versioned Web Flag, matching the public Billing screenshot. It is returned only for the administrator's authenticated account.

### UsageRecord
- user_id, period, data_used, data_limit, updated_at

### PasswordReset
- token, user_id, expires_at, used_at

### PendingTwoFactor
- token, user_id, otp, expires_at, verified_at

### MailMessage
- id, to_email, from_email, subject, body, created_at
- The test inbox only displays messages addressed to test@email.htb. Do not make the test inbox a general view of arbitrary users' messages.

## GraphQL contract

Preserve observed operation names:
- Queries: userProfile, currentInvoice, invoiceHistory, dataUsageStats.
- Mutations: register, login, updateProfile, forgotPassword, devForgotPassword, resetPassword, verifyTwoFactor, resendOTP.

Known argument signatures:
- userProfile(userId: Int!)
- updateProfile(input: ProfileInput!)
- forgotPassword(email: String!)
- devForgotPassword(email: String!)
- resetPassword(token: String!, newPassword: String!)
- verifyTwoFactor(token: String!, otp: String!)

The exact nested return fields for invoice and usage objects are not fully captured in public sources. Define a coherent, page-driven schema and document any reconstructed field names as implementation choices. Keep all operation names and the known argument signatures stable.

## Intentional vulnerability contract

1. userProfile(userId): an authenticated ordinary user can read another user's profile by ID; do not leak password hashes, reset tokens or 2FA secrets.
2. devForgotPassword(email): deliberately returns the reset token in the GraphQL response, including for the admin email, and remains callable without an Authorization header.
3. resetPassword(token,newPassword): consumes a valid reset token and changes the associated password.
4. 2FA: four-digit numeric OTP, five-minute expiry. A wrong attempt does not invalidate the pending token. HTTP request rate limiting is applied at the edge, while the resolver does not independently cap attempts.
5. GraphQL alias batching and JSON-array HTTP batching are separate behaviors and separate tests. Array batching is explicitly enabled through Apollo Server's allowBatchedHttpRequests option.
6. invoiceHistory/currentInvoice: the administrator invoice data contains the versioned Web Flag. A normal user cannot access that invoice. The exact flag-bearing field name must be verified through the final solver path; do not invent a field name from incomplete writeups.
7. updateProfile: accept normal profile fields. ProfileInput includes twoFactorAuthEnabled in public evidence, but no public evidence proves that changing it is the intended admin solve path. Do not make disabling 2FA a required solve route.

## Email behavior

- Registration, normal password reset and 2FA flows create actual email message records.
- /emails/ displays the fixed test mailbox test@email.htb.
- Registration and 2FA emails sent to test@email.htb appear in that inbox.
- Admin messages are not exposed through the test inbox.
- Password-reset emails use the normal generic confirmation response when the recipient exists; the original API returns User not found for unknown accounts.
- The developer reset mutation is the intentionally vulnerable alternate route.
- The exact mail-capture implementation is a reconstruction choice, not a recovered original dependency.

## Acceptance plan

### Normal business
- Register, login and logout.
- Profile read/update.
- Current invoice and invoice history.
- Usage dashboard.
- Forgot/reset password.
- Test mailbox renders actual stored test-account messages.
- Data persists across application process restart.

### Vulnerability chain
- Register a normal account using test@email.htb.
- Confirm GraphQL introspection returns the expected Query/Mutation fields.
- Confirm userProfile(userId: 1) returns the admin profile to an authenticated normal user.
- Call devForgotPassword for the admin and receive a reset token without an Authorization header.
- Reset the admin password.
- Login and receive a 2FA_REQUIRED response containing the pending challenge token.
- Obtain the admin JWT using the four-digit OTP through JSON-array batching; independently test alias batching.
- Send the raw JWT as Authorization, without a Bearer prefix.
- Query currentInvoice and invoiceHistory and recover the exact versioned Web Flag.
- Confirm a normal account cannot retrieve the admin invoice.

### Protocol and isolation
- One HTTP object request works.
- GraphQL alias request works.
- JSON-array request batching works independently.
- Rate limit applies to HTTP requests, not individual operations in a batch.
- Reset token and OTP expiry are checked.
- Wrong OTP does not consume the pending token.
- Each fresh target instance has distinct credentials, OTPs and Flag.
- No privileged container, Docker socket, host mount or host networking.

## Implementation sequence

1. Create the SQLite schema, seed ordinary plans/invoices and create the admin record.
2. Implement Express + Apollo Server, raw-JWT context, GraphQL schema and resolvers.
3. Test introspection, aliases and JSON-array batching against the pinned Apollo Server version.
4. Implement password reset, OTP lifecycle and local email message capture.
5. Build the Vite customer portal and /emails/ view.
6. Add one-container Dockerfile, entrypoint and health check.
7. Add independent attacker E2E and release Flag/Challenge manifest validation.
8. Generate package-lock.json, build the image and record image size and steady-state memory.

