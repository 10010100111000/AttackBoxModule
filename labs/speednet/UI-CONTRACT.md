# SpeedNet UI and API contract

**Branch:** lab/htb-speednet
**Status:** first UI and backend implementation committed; runtime verification pending.
**Visual source:** public SpeedNet screenshots linked in FRONTEND-RESEARCH.md.

## Pages and behavior

- /login — centered Wi-Fi mark, sign-in form, remember-me and forgot-password link.
- /register — customer registration.
- /forgot-password and /reset-password?token=... — real password reset flow.
- /2fa — original four-digit verification URL after a 2FA-required login (/two-factor is an internal compatibility alias).
- /profile — editable customer fields and 2FA switch.
- /billing — current invoice and invoice history; each download icon retrieves a real CSV for an invoice owned by the authenticated user.
- /usage — usage statistics from SQLite.
- /emails/ — fixed test mailbox; welcomes and password-reset/OTP messages are real database records read through GET /emails/api/messages.

## Visual fidelity

- Login and profile pages follow the public screenshots' centered white surfaces, pale background, purple/indigo action color, restrained borders and simple line icons.
- Billing follows the visible invoice number/date/amount/status/download columns.
- Desktop-only layout is intentional; do not add mobile-specific redesign.
- The main frontend uses vanilla TypeScript and custom CSS. No third-party UI template or complete ISP frontend source was copied.
- Vite is retained because a Vite-built original bundle is evidenced. React/Vue are not asserted.

## Confirmed by public evidence

- /graphql endpoint and enabled introspection.
- Original response headers: `Server: nginx/1.28.0`, `X-Powered-By: Express`, `Access-Control-Allow-Origin: *`.
- Queries: userProfile, currentInvoice, invoiceHistory, dataUsageStats.
- Mutations: register, login, updateProfile, forgotPassword, devForgotPassword, resetPassword, verifyTwoFactor, resendOTP.
- userProfile(userId: Int!) exposes id, address, dataUsage, email, firstName, lastName, nextBillingDate, phoneNumber, plan, planStatus, trialEndDate, twoFactorAuthEnabled and username to an authenticated caller without object-level authorization. Public introspection shows Plan values BASIC/PREMIUM/BUSINESS and PlanStatus values TRIAL/ACTIVE/INACTIVE.
- updateProfile accepts ProfileInput with firstName, lastName, address, phoneNumber and twoFactorAuthEnabled.
- Login can return data.login=null with a 2FA_REQUIRED:<token> GraphQL error and extensions.code UNAUTHENTICATED; verifyTwoFactor accepts token and four-digit OTP.
- OTP expires in five minutes; incorrect attempts do not invalidate the pending token in the observed behavior.
- Registering test@email.htb produces a welcome email in the fixed mailbox. An unknown address on normal forgotPassword returns User not found.
- Original 2FA UI path is /2fa, not /two-factor.
- The raw JWT is sent in the Authorization header without a Bearer prefix.
- The public Billing screenshot places the Flag value in the invoice-number column.
- /emails/ is a separate helper surface for test@email.htb.

## Reconstruction choices, not claims about the original schema

- register(email, password, firstName, lastName) returns { token, user }; firstName and lastName are optional at the GraphQL schema boundary.
- Invoice returns id, invoiceNumber, date, amount and status. The id is used by our real CSV download route.
- UsageStats returns period, dataUsed, dataLimit and percentage.
- /emails/api/messages is a local mailbox data route; it only returns messages addressed to test@email.htb.
- Node 26.15.1, Express 5.3.0, Apollo Server 6, GraphQL 17, SQLite, bcryptjs, jsonwebtoken and the selected exact package versions are reconstruction choices. Nginx 1.28.0 and the Express family are supported by original response headers.
- The HTTP limiter uses 8 requests per 7 seconds as a reconstruction of the observed request-based limit; public sources do not establish that exact threshold as the original configured value.

## Files

- index.html, vite.config.ts
- src/client/main.ts, src/client/api.ts, src/client/styles.css
- server/database.js, server/schema.js, server/app.js, server/index.js
- flags/releases/0.1.0.json and flags/web.txt
- tests/normal-business.test.js and scripts/validate_release.py
