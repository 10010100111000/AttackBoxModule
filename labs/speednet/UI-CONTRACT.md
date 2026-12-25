# SpeedNet UI reconstruction contract

**Branch:** lab/htb-speednet
**Status:** first UI implementation committed; API integration awaits server implementation.
**Visual source:** public SpeedNet screenshots linked in FRONTEND-RESEARCH.md.

## Pages implemented

- /login — centered Wi-Fi mark, heading, create-account link, white login card, email/password fields, remember-me, forgot-password link and purple sign-in action.
- /register — account creation form.
- /forgot-password — email reset request.
- /reset-password?token=... — set and confirm a new password.
- /two-factor — four-digit verification screen.
- /profile — profile settings, contact details, 2FA switch and Save Changes.
- /billing — current-invoice summary and invoice history table.
- /usage — usage summary and progress bar.
- /emails/ — separate fixed test mailbox view.

## Visual fidelity

- The login and profile pages follow the public screenshots' centered white surfaces, pale background, purple/indigo action color, restrained borders and simple line icons.
- The billing table follows the visible invoice number/date/amount/status/download columns.
- Desktop-only layout is intentional; do not add mobile-specific redesign.
- The main frontend uses vanilla TypeScript and custom CSS. No third-party UI template or complete ISP frontend source was copied.
- Vite is retained because a Vite-built original bundle is evidenced. React/Vue are not asserted.

## API contract: evidence vs reconstruction

Confirmed by public evidence:
- /graphql endpoint.
- login returns a token and user identity when no 2FA is required.
- 2FA-required login exposes a 2FA_REQUIRED:<token> error.
- userProfile(userId: Int!) fields include id, email, firstName, lastName, address, phoneNumber and twoFactorAuthEnabled.
- updateProfile accepts ProfileInput and public examples include firstName, lastName, address, phoneNumber and twoFactorAuthEnabled.
- Invoice history visibly includes invoice number, date, amount, status and a download affordance.
- The Flag is displayed in an invoice-number cell in the public Billing screenshot.
- /emails/ is a separate mailbox page for test@email.htb.

Reconstruction choices made by the initial frontend client (must be matched by our own server schema; not claims about the original):
- register(email, password, firstName, lastName) returns a token and user.
- Invoice scalar fields are invoiceNumber, date, amount, status.
- Usage scalar fields are period, dataUsed, dataLimit, percentage.
- The mailbox page loads GET /emails/api/messages and receives { messages: [...] }.
- The frontend stores the JWT and user identity in localStorage and sends the raw JWT in the Authorization header (the raw-header behavior is evidenced).

Before final acceptance, test the client against the implemented server and adjust only the reconstruction contract if necessary. Do not report the inferred register arguments or usage fields as recovered original schema.

## Files

- index.html
- vite.config.ts
- src/client/main.ts
- src/client/api.ts
- src/client/styles.css
