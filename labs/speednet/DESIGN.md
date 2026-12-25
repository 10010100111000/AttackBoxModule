# SpeedNet implementation design

**Branch:** `lab/htb-speednet`
**Status:** design locked; application implementation pending
**Source boundary:** the original application repository was not found. This is an independent behavioral reconstruction from public evidence, not recovered original code.

## Product shape

Build a compact but complete ISP customer portal with real daily workflows:
- Public ISP landing page and service plans.
- Registration and login.
- Profile page with editable contact details and 2FA setting.
- Billing page with current invoice and invoice history.
- Usage page with monthly usage data.
- Forgot/reset password screens.
- A separate `/emails/` inbox view for the fixed test mailbox `test@email.htb`.

Do not turn the application into a single GraphQL endpoint demo. Pages must use the same API and persistent records as the attack path.

## Runtime architecture

One Debian-based Docker target, two processes:
- Node.js API service on loopback, serving GraphQL and the static Vite build.
- Nginx front door on TCP 80, proxying `/graphql`, serving the SPA, and routing `/emails/`.

Use a real persistent SQLite database for users, plans, invoices, usage records, password-reset tokens and pending 2FA sessions. SQLite is sufficient for one target container and keeps the image small. Do not present SQLite as original HTB technology; it is a reconstruction choice.

Use a real GraphQL implementation:
- Apollo Server 3 + Express 4 + GraphQL 16.
- Enable HTTP JSON-array batching deliberately, subject to a regression test.
- Preserve GraphQL alias semantics naturally through GraphQL execution.
- Keep introspection enabled as part of the challenge behavior.
- Apply request-level throttling to the HTTP endpoint, but do not add per-resolver throttling that would erase the intended batching weakness.
- Enforce authentication on protected fields except where the source behavior explicitly demonstrates a broken authorization boundary.

Use a Vite + React frontend. This mirrors the publicly observed Vite bundle without claiming original source recovery.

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

### Plan
- id, name, speed, monthly_price, description, active

### Invoice
- id, user_id, invoice_number, billing_period, issue_date, due_date, amount, status, description
- One administrator invoice contains the versioned Web Flag in an invoice-visible field. The Flag must not be exposed to non-admin users.

### UsageRecord
- id, user_id, period, data_used_gb, plan_limit_gb, updated_at

### PasswordReset
- token, user_id, expires_at, used_at

### PendingTwoFactor
- token, user_id, otp, expires_at, verified_at

## GraphQL contract

Preserve observed operation names:
- Queries: `userProfile`, `currentInvoice`, `invoiceHistory`, `dataUsageStats`.
- Mutations: `register`, `login`, `updateProfile`, `forgotPassword`, `devForgotPassword`, `resetPassword`, `verifyTwoFactor`, `resendOTP`.

The exact nested return fields for invoice and usage objects are not fully captured in public sources. Define a coherent, page-driven schema and document any reconstructed field names as implementation choices. Keep all operation names and the known argument signatures stable.

## Intentional vulnerability contract

1. `userProfile(userId)`: an authenticated ordinary user can read another user's profile by ID; do not leak password hashes, reset tokens or 2FA secrets.
2. `devForgotPassword(email)`: deliberately returns the reset token in the GraphQL response, including for the admin email.
3. `resetPassword(token,newPassword)`: consumes a valid reset token and changes the associated password.
4. 2FA: four-digit numeric OTP, five-minute expiry. A wrong attempt does not invalidate the pending token. HTTP request rate limiting is applied at the edge, while the resolver does not independently cap attempts.
5. GraphQL alias batching and JSON-array batching must be separate tests. Array batching must be supported by the selected Apollo HTTP integration; if not, change the integration or implement a narrowly scoped HTTP batch adapter rather than silently substituting aliases.
6. `invoiceHistory`: administrator invoice data includes the versioned Web Flag. A normal user cannot access that invoice.
7. `updateProfile`: accept normal profile fields. Whether changing `twoFactorAuthEnabled` is a valid original path is not sufficiently corroborated; do not make this a required solve route. Keep the admin UI and mutation behavior consistent with the selected source interpretation and record the variance.

## Email behavior

- All outbound messages are real generated records in a local mailbox table.
- `/emails/` displays the fixed test mailbox.
- Registration and 2FA emails sent to `test@email.htb` appear in that inbox.
- Admin messages are not exposed through the test inbox.
- Password-reset emails use the normal generic confirmation response.
- The developer reset mutation is the intentionally vulnerable alternate route.

## Acceptance plan

### Normal business
- Landing page, plan browsing, register, login, logout.
- Profile read/update.
- Current invoice and invoice history.
- Usage dashboard.
- Forgot/reset password.
- Test mailbox renders actual stored test-account messages.
- Data persists across application process restart.

### Vulnerability chain
- Register normal account.
- Confirm GraphQL introspection returns the expected Query/Mutation fields.
- Read admin profile through `userProfile(userId: 1)`.
- Call `devForgotPassword` for the admin and receive a reset token.
- Reset admin password.
- Login and receive a 2FA-required response with pending token.
- Obtain admin JWT using the four-digit OTP through the intended batch behavior.
- Query `invoiceHistory` and recover the exact versioned Web Flag.
- Confirm normal account cannot retrieve the admin invoice.

### Protocol and isolation
- One HTTP object request works.
- GraphQL alias request works.
- JSON-array request batching works independently.
- Rate limit applies to HTTP requests, not individual operations in a batch.
- Reset token and OTP expiry are checked.
- Each fresh target instance has distinct credentials, OTPs and Flag.
- No privileged container, Docker socket, host mount or host networking.

## Implementation sequence

1. Build the schema, SQLite store, auth/reset/2FA services and resolver tests.
2. Add invoice and usage business data and resolver authorization tests.
3. Add the Vite customer portal.
4. Add `/emails/` mailbox view.
5. Add Nginx, health check and one-container entrypoint.
6. Add independent attacker E2E and release Flag/Challenge manifest validation.
7. Verify image size and steady-state memory before considering publication.
