# SpeedNet frontend source research

**Branch:** lab/htb-speednet
**Research status:** public frontend/source search completed; no matching complete application repository identified.
**Scope:** customer portal UI (login, profile, billing, usage) and the separate /emails/ mailbox surface.

## 1. Screenshots inspected

Public screenshots were retrieved from the SpeedNet write-up repository:
- https://github.com/varandaa/WriteUps-By-varanda/blob/main/HTB/Challs/Web/Speednet/Speednet-login.png
- https://github.com/varandaa/WriteUps-By-varanda/blob/main/HTB/Challs/Web/Speednet/Speednet-user.png
- https://github.com/varandaa/WriteUps-By-varanda/blob/main/HTB/Challs/Web/Speednet/Speednet-flag.png

Observed main-portal UI:
- Login: centered Wi-Fi mark, "Sign in to your account", "Or create a new account", a white form card, Email address/Password, Remember me, Forgot your password?, and a purple/indigo primary button.
- Profile: white bordered card, Profile Settings heading, two-column first/last name and email/phone fields, full-width address, a Two-Factor Authentication row with a switch, and a purple Save Changes button.
- Billing: simple invoice table with invoice number, date, amount, status and download action.

The visual language is consistent with Tailwind utility styling and a common Tailwind-style authentication pattern. This is a visual inference only. The screenshots do not expose HTML class names, source maps, package metadata or framework identifiers. The login heading and labels are generic and appear in many unrelated Tailwind templates; they do not identify a unique source repository.

## 2. Open-source project searches

### Exact application/source searches
Searched public GitHub code and repositories using:
- SpeedNet / SpeedNet ISP
- test@email.htb
- admin@speednet.htb
- userProfile, currentInvoice, invoiceHistory, dataUsageStats
- devForgotPassword, verifyTwoFactor, resendOTP
- Profile Settings, Two-Factor Authentication, Save Changes
- login screenshot text and UI labels

No complete source repository for the SpeedNet main portal, Vite source tree, package manifest, backend, seed data or Docker image was found.

### Same-name / similar ISP projects checked

1. https://github.com/aliakbar192/isp-billing-system
   - A genuine open-source ISP billing application.
   - Its README describes NestJS backend, React frontend, Ant Design 5, TailwindCSS, MongoDB and REST endpoints.
   - Product scope is a SuperAdmin/Admin billing and customer-management dashboard with automated billing and transaction approvals.
   - Its documented stack and business/API structure do not match SpeedNet's small customer portal, GraphQL operations, profile/2FA flow or Vite bundle evidence.
   - Not the SpeedNet source; do not adopt it.

2. https://github.com/Onesmuschege/primebill-frontend
   - React + Vite + Tailwind ISP OSS/BSS frontend with tenant admin, client portal, billing and NOC features.
   - Its README declares the frontend license proprietary and describes a much broader platform.
   - No evidence connects it to SpeedNet; do not adopt it.

3. https://github.com/Rolipxndx/speednet-isp
   - Same-name ISP panel, but React/Vite + Supabase and no matching GraphQL contract or challenge behavior.
   - Not the SpeedNet source.

4. https://github.com/djnugent/SpeedNet
   - Unrelated video speed-estimation neural network.
   - Not relevant.

5. https://github.com/artin122221/speednet-api
   - Unrelated VPN/configuration panel.
   - Not relevant.

### Generic authentication templates checked

- https://github.com/davidgrzyb/tailwind-auth-template
  - MIT-licensed Tailwind login/register page template.
  - Its actual layout is a split-screen image/login design with "Welcome", Email and Password labels. It does not match the centered SpeedNet card, Wi-Fi mark or Profile Settings page.
- https://github.com/vulpemventures/banco/blob/master/web/login.html
  - Uses the same generic "Sign in to your account" / Remember me / Forgot your password wording and Tailwind utility classes.
  - Its markup has a different form layout and a different registration placement. This is evidence that the copy is generic Tailwind UI language, not proof of source reuse.
- https://github.com/DibyadyutiDas/login
  - A React/Tailwind/Lucide login example with similar generic copy, but different icon placement, colors and form structure.

No exact source/template match was identified. Do not attribute SpeedNet to any of these repositories.

## 3. Challenge creator lead

The public challenge-trace metadata lists creator handle `lordrukie`. Public repositories and code searches under that handle did not reveal SpeedNet frontend source or a matching GraphQL implementation. This is only a public-repository check; it cannot rule out private or deleted source.

## 4. Separate /emails/ surface

The mailbox is a separate page at /emails/ and should not be treated as proof of the main portal's framework.

A public Armaxis reconstruction contains a similar fixed test-mailbox banner and a simple Bootstrap/Nunjucks inbox backed by MailHog:
- https://github.com/Idriz4work/HTB/blob/main/web_armaxis/email-app/views/home.html
- https://github.com/Idriz4work/HTB/blob/main/web_armaxis/email-app/package.json

That implementation uses Express 4, Nunjucks 3, Bootstrap and the MailHog client. It is an Armaxis reconstruction, not evidence that SpeedNet uses the same source or dependency versions. Treat it as a possible reusable pattern for the auxiliary mailbox only, not as a confirmed SpeedNet component.

## 5. Conclusion

- No complete public open-source project matching the SpeedNet main frontend was found.
- The screenshots suggest a custom ISP portal built with a common Tailwind-style UI pattern, possibly adapted from a generic authentication component.
- Vite is confirmed by public write-up evidence; React/Vue and the exact CSS/UI library remain unconfirmed.
- The similar open-source ISP billing projects are different products and should not be used as the base.
- The mailbox page is a separate surface; a similar MailHog/Bootstrap implementation exists in another HTB lab reconstruction, but reuse is unproven.

## 6. Implementation consequence

Do not clone a generic ISP product and rename it SpeedNet. Rebuild the visible portal from the screenshots and observed workflows. Keep the current Vite-based reconstruction boundary. Tailwind CSS can be selected as a practical styling layer if we want to reproduce the visual language, but record it as a reconstruction choice rather than an identified original dependency. Keep the main portal and /emails/ implementation separate.
