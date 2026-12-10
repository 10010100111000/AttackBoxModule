# Main Frontend Review Tracker

> Updated 2026-12-10 after PR #250 merged into main at `de13337`. Its tested head `214d42b` passed all 125 GitHub checks. This follow-up uses `audit/main-release-followup` and keeps the review consolidated.
> Normal browser-path reports and selected screenshots have been reviewed for all seven previously partial Labs. The follow-up's application/test commit `5145de2` passed corrected Principal and OverGraph normal-flow runs, including replacement screenshots. This ledger does not certify reproduction of every original-machine page; use MAIN_RELEASE_READINESS_REVIEW.md for that wider audit.

## Review standard

For each Lab, inspect the real player-facing web surface rather than relying on attack-chain CI alone:

1. Inventory every intended public/authenticated page and route.
2. Check visible navigation, links, anchors, forms, errors, empty states and page-to-page flow.
3. Verify normal business workflows actually work; no fake success, dead links or mock APIs.
4. Check the page structure and visual quality at desktop size. Original pixel-perfect recreation is not required; avoid generic AI-looking gradients/cards and keep the site's source-backed style.
5. Apply Source First: identify original application/template, pinned version, license and what is reused versus reconstructed.
6. Preserve the real vulnerable component, route, data flow, privilege boundary, Flags and Challenge answers.
7. Desktop browser tests are added where useful. **No mobile viewport/device testing.**

## Snapshot counts

| Status | Labs | Meaning |
|---|---:|---|
| Reviewed | 68 | The existing 61 reviews plus all seven additions. Principal and OverGraph corrected normal-flow evidence is linked below. Scope is the routes and business checks in each report. |
| Partial | 0 | No pending item within the scoped normal-page review. Full original-page/rabbit-hole comparisons remain separate. |
| Not reviewed | 0 | All applicable Labs have scoped normal-page review evidence; original-machine completeness remains a separate audit. |
| Not applicable | 2 | Expressway and Funnel are intentionally network-services Labs with no HTTP/Web application; no frontend review or mock site applies. |
| **Not fully complete** | **0** | Partial + Not reviewed; excludes the two not-applicable service Labs. |
| **Total in main** | **70** | Includes Yummy, Principal, Titanic, Facts, Crossfit, OverGraph and Guardian added after the 63-Lab baseline. |

This tracker separates completed work from partial evidence rather than counting every successful attack-chain E2E as a frontend review. Pollution, Expressway, Caption and Oouch were added to `main` after the original 59-Lab baseline. Bike, Codify, Down, Outbound, Pollution, Precious, Previous, Shared, Shocker, Soulmate, Strutted, Artificial, Sau, Caption and Oouch have completed independent desktop browser reviews.

## Reviewed — 68

| Lab | Existing main evidence |
|---|---|
| Alert | PR #149, #196 — contact feedback and inert Donate control |
| Artificial | Audit branch CI #47753886138 — 1440×1000 Chromium verifies the public home, registration/duplicate feedback, authenticated navigation, learner dashboard, benign HDF5 upload and real inference, invalid/valid login, cross-account model isolation, logout and protected-route redirect. All 80 checks passed; screenshots and report uploaded. PR #225's head commit is already an ancestor of this audit branch, so its navigation/auth changes are included in this reviewed snapshot. [CI #47753886138](https://github.com/10010100111000/AttackBoxModule/actions/runs/47753886138) |
| Base | PR #174 — real public contact workflow |
| Bike | Audit branch CI #47700612945 — 1440×1000 desktop Chromium verifies the landing page, local stylesheet, required subscription form, normal POST result, no horizontal overflow and no browser JavaScript errors. Screenshots and a 14-check report were uploaded. [CI #47700612945](https://github.com/10010100111000/AttackBoxModule/actions/runs/47700612945) |
| Bashed | PR #233 — public website and normal workflows |
| BoardLight | Audit branch CI #105 — desktop Chromium verifies public Home/About/Services/Contact, contact validation and persistence, native Dolibarr login, Customers/Products/Orders/Invoices and Website editor; full Web → SSH → Root, restart and health checks passed. [CI #105](https://github.com/10010100111000/AttackBoxModule/actions/runs/47629979076) |
| BountyHunter | PR #238 — public pages and desktop browser acceptance |
| Cap | PR #230 — dashboard navigation and downloads |
| Oouch | Audit branch CI #47794833663 — 1440×1000 Chromium verifies both Consumer and Authorization applications: public home, registration/duplicate feedback, login/logout, profile and profile persistence, OAuth landing, contact form, local stylesheets, navigation and role boundaries. All 128 checks passed; screenshots inspected. Synthetic accounts and contact content only; the administrator Documents page was never loaded, read or screenshotted because it contains the Web checkpoint Flag. [CI #47794833663](https://github.com/10010100111000/AttackBoxModule/actions/runs/47794833663) |
| Caption | Audit branch CI #47790145702 — 1440×1000 Chromium verifies portal login, operator/supervisor dashboards, firewall/router filtering, support-ticket creation and persistence, JWT session survival across the confirmation flash, role boundaries, and authenticated browsing of both private GitBucket repositories. All 79 checks passed; screenshots inspected. The target build now downloads the official Varnish 6.6.2 archive from the working release path and verifies its published SHA-256. [CI #47790145702](https://github.com/10010100111000/AttackBoxModule/actions/runs/47790145702) |
| Cat | Audit branch CI #105 — desktop Chromium verifies public routes, local assets, registration/login, contest uploads, admin detail/reject/accept and empty state; full Web → SSH → Gitea → Root chain and three Flags pass. [CI #105](https://github.com/10010100111000/AttackBoxModule/actions/runs/47630720008) |
| Chemistry | PR #210 — Home/Login/Register/Dashboard/Structure and Monitor workflows |
| CodePartTwo | Audit branch CI #105 — desktop Chromium verifies landing, Login/Register, source download, Dashboard, JavaScript result/error states, save/load/delete and logout; normal business, persistence and independent Web → User → Root E2E all pass. [CI #105](https://github.com/10010100111000/AttackBoxModule/actions/runs/47631620334) |
| Codify | Audit branch CI #47701149923 — 1440×1000 Chromium verifies all six real pages, local assets and every internal link, the editor's normal JavaScript execution and validation states, and direct access through both Apache and Express. All 88 checks passed; screenshots inspected. [CI #47701149923](https://github.com/10010100111000/AttackBoxModule/actions/runs/47701149923) |
| Code | PR #163 — editor, account, snippet CRUD and visible navigation |
| Conversor | PR #169 — real conversion, report download and cleanup |
| Cronos | PR #183, #229 — source-backed public landing and admin navigation |
| Cursed Stale Policy | PR #173, #186, #190 — guide links, navigation and WebSocket handling |
| Devvortex | PR #176, #187 — original-style agency pages and public routes |
| Down | Audit branch CI #47701783329 — 1440×1000 desktop Chromium verifies the public URL checker, normal success and unsupported-protocol feedback, hidden `expertmode=tcp` form, required IP/port fields, actual localhost TCP check and invalid-IP feedback. All 17 checks passed; screenshots inspected. [CI #47701783329](https://github.com/10010100111000/AttackBoxModule/actions/runs/47701783329) |
| Delivery | Audit branch CI #105 — desktop Chromium verifies landing and corrected guest ticket-status CTA, osTicket guest form/account screens, ticket thread/email visibility, wrong-email denial, Mattermost 5.30 login, team-selection/onboarding and Internal channel. Full Web → SSH → Root, SMTP and restart persistence pass. [CI #105](https://github.com/10010100111000/AttackBoxModule/actions/runs/47637705815) |
| Django Debug XSS | PR #178 — normal registry browsing |
| Dog | PR #164, #236 — Backdrop business flows and native password-reset email |
| Editorial | PR #143, #199 — author submission, receipt lookup and source-backed page state |
| Environment | PR #167, #181 — newsletter and profile/avatar workflows |
| Era | PR #185 — registration exposed through the public portal |
| Forge | PR #155, #211 — real gallery and FTPS import workflow |
| Gavel | PR #156, #171, #211 — auction pages, bids, expiry and history |
| GoodGames | PR #158, #177, #188 — signup, contact, article links and comments |
| HackNet | Audit branch CI #105 — desktop Chromium verifies registration/login, profile privacy/editing, avatar upload, Explore, post creation, likes/comments, search, contact requests, private messaging/unread state and logout. Normal-business smoke, per-session Explore cache isolation, restart persistence and the independent five-Flag Kali player path pass. [Browser CI #47641323107](https://github.com/10010100111000/AttackBoxModule/actions/runs/47641323107); [player path #47640765334](https://github.com/10010100111000/AttackBoxModule/actions/runs/47640765334) |
| Health | Audit branch CI #47684062468 — desktop Chromium verifies homepage, local CSS, real Test callback, task Create/detail/Delete, loopback rejection and cron validation. Normal business and the full redirect SSRF → Gogs SQLi → SSH User → root scheduler → SSH Root chain pass; all three player-retrieved Flags match the release. [CI #47684062468](https://github.com/10010100111000/AttackBoxModule/actions/runs/47684062468) |
| Headless | PR #153 — support inquiry and ticket receipt |
| Inject | PR #165, #180 — image gallery, search and navigation |
| Imagery | Audit branch CI #47689947105 — desktop Chromium verifies landing, guest gates, registration/login, image upload, collection filters, image deletion, report submission/reset and test-user ImageMagick rotation/Transformed collection; target-local admin Chromium reviews the stored-XSS report; the independent player recovers Web, User and Root Flags through the original three-stage chain. Restart and runtime checks pass. [CI #47689947105](https://github.com/10010100111000/AttackBoxModule/actions/runs/47689947105) |
| Intense | PR #151 — SQLite-backed community board and forms |
| Ledger | PR #179, #211 — seller/admin pages, invoice workflows and PDF download |
| Nibbles | PR #138, #191 — application fidelity and reachable CMS links |
| Outbound | Audit branch CI #47702988059 — 1440×1000 Chromium verifies Roundcube login/session persistence, Tyler compose and real SMTP/Sent delivery, Jacob inbox/search/message reading, and identity settings save/reload/restore. All 33 checks passed; screenshots inspected. [CI #47702988059](https://github.com/10010100111000/AttackBoxModule/actions/runs/47702988059) |
| Nocturnal | Audit branch CI #47691882371 — desktop Chromium verifies guest pages, registration/login, file upload/list/open/search/replace/delete and member/admin access; the same CI passes the four-stage IDOR → command injection → SSH → ISPConfig root chain with all four versioned Flags. [CI #47691882371](https://github.com/10010100111000/AttackBoxModule/actions/runs/47691882371) |
| NodeBlog | PR #145, #204 — author edit workflows and logout |
| OpenAdmin | PR #235 — previous review baseline; preserve native ONA login/session and real attack chain |
| Pebbles | PR #137 — authentic Apache :8080 /zm web surface |
| Previous | Audit branch CI #47738538620 — 1440×1000 Chromium verifies the public landing page, same-host anonymous Docs/download redirects, invalid and valid NextAuth sign-in, protected Docs navigation, local CSS, no inert links and the normal TypeScript example download. All 49 checks passed. Screenshot review found and fixed the blank Examples card code icon. The Examples page is deliberately excluded from screenshots because it contains the Web Flag. [CI #47738538620](https://github.com/10010100111000/AttackBoxModule/actions/runs/47738538620) |
| Precious | Audit branch CI #47703331274 — 1440×1000 Chromium verifies the URL-to-PDF page, required URL input, empty-field browser validation, unsupported-protocol feedback and a real PDFKit/wkhtmltopdf download with a valid `%PDF-` signature. All 12 checks passed; screenshot inspected. [CI #47703331274](https://github.com/10010100111000/AttackBoxModule/actions/runs/47703331274) |
| Pollution | Audit branch CI #47704220803 — 1440×1000 Chromium verifies Collect public/contact/register/login/logout/admin-denial flows, real MyBB terms agreement/registration/login/thread/permission-checked attachment download, and Developer Basic Auth/application login/navigation/logout. All 60 checks passed. Fixed two real UI defects found during screenshot review: stray PHP output in the Developer Portal header and the missing Collect `/logout` rewrite. Screenshots inspected. [CI #47704220803](https://github.com/10010100111000/AttackBoxModule/actions/runs/47704220803) |
| Perfection | Audit branch CI #47693944790 — desktop Chromium verifies Home/About, calculator navigation, five-row form, local CSS, normal weighted result, invalid-weight and category-allowlist feedback; the same workflow passes HTTP ERB SSTI → Hashcat → SSH → sudo, exact User/Root Flags and restart. [CI #47693944790](https://github.com/10010100111000/AttackBoxModule/actions/runs/47693944790) |
| Photobomb | PR #141, #239 — catalog, gallery, help, quote and real printer flow |
| Race | PR #236 — desktop Chromium page create/edit/save/render/delete and reset email |
| Soulmate | Audit branch CI #47741541285 — full CrushFTP-containing target built successfully; 1440×1000 Chromium verifies the dating-site homepage, registration, invalid/valid login, dashboard, profile update, invalid/valid avatar upload, logout/session enforcement and the real CrushFTP WebInterface login page. All 51 checks passed. Screenshot review found and fixed the dashboard's concatenated account details; the final synthetic avatar is visible in the profile preview. [CI #47741541285](https://github.com/10010100111000/AttackBoxModule/actions/runs/47741541285) |
| Sau | Audit branch CI #47753840162 — 1440×1000 Chromium verifies Request Baskets creation, token, configuration, forwarding, request history and deletion, plus Maltrail's real login/session, dashboard, APIs and assets through the native basket prefix. All 47 checks passed; screenshots inspected. [CI #47753840162](https://github.com/10010100111000/AttackBoxModule/actions/runs/47753840162) |
| Shared | Audit branch CI #47740816040 — 1440×1000 Chromium verifies the public storefront, category/search/product detail, cart add/update, secure cart-cookie transfer to the separate checkout host, local test-order submission, Help/About/Contact and empty checkout. All 69 checks passed; homepage, product, cart, checkout and success screenshots inspected. Uses synthetic customer/test-payment data only; no real payment gateway. [CI #47740816040](https://github.com/10010100111000/AttackBoxModule/actions/runs/47740816040) |
| Shocker | Audit branch CI #47737912001 — desktop Chromium verifies the custom landing page, no CGI path disclosure, the real `/cgi-bin/user.sh` uptime response, clean HTTP body and no browser JavaScript errors. All 10 checks passed; both screenshots inspected. [CI #47737912001](https://github.com/10010100111000/AttackBoxModule/actions/runs/47737912001) |
| Strutted | Audit branch CI #47743759596 — 1440×1000 Chromium verifies the real multipart uploader, invalid/valid image handling, stored PNG preview, share-link and direct-image retrieval, unknown-share 404, How/About navigation, project ZIP download and no JavaScript errors. All 46 checks passed. Fixed Struts field-error rendering and made the share page resolve stored image paths from the app root. Screenshots inspected. [CI #47743759596](https://github.com/10010100111000/AttackBoxModule/actions/runs/47743759596) |
| Soccer | PR #150, #208 — supporter portal and ticket workflows |
| Trick | PR #144 — Payroll business data and navigation |
| Underpass | PR #192, #236 — native daloRADIUS subscriber CRUD and documented boundaries |
| Usage | PR #166, #202 — Daily Blogs community and Challenge access review |
| Validation | PR #240 — real registration/account flow and cookie behavior |
| WonderCMS XSS | PR #200 — publisher pages and contact form |
| Zipping | PR #148, #206 — cart, checkout and order receipts |
| Union | PR #241 — eligibility AJAX, qualifier and firewall flow |

| Yummy | [CI #48462561402](https://github.com/10010100111000/AttackBoxModule/actions/runs/48462561402), `yummy-desktop-review`: 50 report checks passed. Reviewed customer dashboard and reservation screenshots; normal paths include navigation, account validation, persisted bookings, ICS, comments, contact and staff-role denial. |
| Titanic | [CI #48462561402](https://github.com/10010100111000/AttackBoxModule/actions/runs/48462561402), `titanic-desktop-review`: 12 report checks passed. Reviewed home/booking screenshot; report covers persisted booking, ticket download, validation and anonymous public Gitea access. Private runbook excluded. |
| Facts | [CI #48462561402](https://github.com/10010100111000/AttackBoxModule/actions/runs/48462561402), `facts-desktop-review`: 14 report checks passed. Reviewed public-home and ordinary-user-profile screenshots; media, registration/login and protected-settings denial are included. |
| Crossfit | [CI #48462561425](https://github.com/10010100111000/AttackBoxModule/actions/runs/48462561425), `crossfit-desktop-review`: 57 report checks passed. Reviewed home and submitted-contact screenshots; normal gym navigation and forms are covered; internal vhosts deny external access. |
| Guardian | [CI #48462562384](https://github.com/10010100111000/AttackBoxModule/actions/runs/48462562384), `guardian-desktop-review`: 71 report checks passed. Reviewed landing, student dashboard and assignment-form screenshots; report covers role denials, safe lecturer/admin pages, Gitea visibility and sign-out. Stage-bearing lecturer/admin pages remain excluded. |

| Principal | [CI #48471160799](https://github.com/10010100111000/AttackBoxModule/actions/runs/48471160799), commit `5145de2`, `principal-desktop-review`: corrected normal-flow report passed all 11 checks. Analyst/manager dashboard screenshots inspected; roles render as USER/MANAGER. This corrects the immediate-read timing assertion exposed by the separate main run. |
| OverGraph | [CI #48471160650](https://github.com/10010100111000/AttackBoxModule/actions/runs/48471160650), commit `5145de2`, `overgraph-desktop-review`: 25 normal-flow report checks passed. Inspected all three replacement notice screenshots: correct notice route, successful create/delete with original notice retained, and screenshot-only body masks. Application records and normal CRUD assertions remain intact. |

## Partial — 0

None within the scoped normal-page review. Earlier Principal role-render and OverGraph artifact issues are corrected and verified above.

### Navigation and link reachability additions

The seven expanded desktop suites exercise visible navigation as well as destination routes:

- Yummy: marketing navigation (Home, Our Story, Menu, Reservations, Journal, Contact), authenticated navigation and customer sign-out.
- Principal: Home, About, Help centre and Sign-in navigation links.
- Titanic: Journeys, Experience and Reservations section anchors.
- Facts: internal public-home links and in-page anchors, excluding the protected Flag-bearing filesystem settings route.
- Crossfit: every primary navigation link and the Join the Club CTA.
- OverGraph: public section anchors, management-portal CTA, workspace sidebar routes, Uploads when available and Admin Sign-in.
- Guardian: university landing-page anchors and portal CTA; help/password-assistance links; student login feedback; dashboard, assignment, submission-form, messages and profile; lecturer submissions/notices; public Gitea repository discovery and source navigation; safe administrator pages; sign-out and role-boundary checks. Flag-bearing lecturer/admin pages are excluded.

All seven additions now have passing scoped normal-flow evidence and selected screenshots reviewed. Principal and OverGraph were additionally verified after the follow-up corrections.

## Not reviewed — 0

None within the scoped normal-page review. This does not close the original-page completeness audit.

## Not applicable — 2

- Expressway — confirmed by `labs/expressway/README.md` and `Dockerfile`: SSH, IKEv1/IPsec and TFTP only; no HTTP listener or player-facing website. Do not invent a frontend or add a mock HTTP service.

- Funnel — confirmed by `labs/funnel/README.md` and `Dockerfile`: real vsftpd, OpenSSH and PostgreSQL only; no HTTP listener or player-facing website. The database is intentionally loopback-only and reached through SSH forwarding. Do not add a mock HTTP service.

## Current working branch

- Baseline: PR [#250](https://github.com/10010100111000/AttackBoxModule/pull/250) merged into main at `de13337`; review history is preserved.
- Follow-up: `audit/main-release-followup`, consolidated across the existing-Lab audit. No per-Lab PRs.
- Current scoped review count: 68 reviewed, zero partial, two network-only Labs not applicable. These counts describe normal-page evidence, not first-release deployment or every original page.
- User confirmed on 2026-12-10 that no Challenges have been published. No record migration is needed; over-specific Quiz titles can be corrected before first publication.
- The follow-up removes leaked instructions from 50 Challenges across 23 Labs and preserves all answer values, matching rules, stage order and Lab bindings. See MAIN_RELEASE_READINESS_REVIEW.md.
- Local `.htb` virtual-host names still exist in some Labs. They are not evidence of external traffic; changing them requires coordinated service, cookie, callback, discovery and normal-flow checks.
- Desktop review only. No mobile or window-size sweep is requested.

### Union exploration follow-up

Union now has working Rules, Schedule and Updates pages inferred from the existing tournament business. They share navigation with eligibility and challenge forms, have useful event content and return to the entry point. These are documented reconstruction additions. The expanded desktop Chromium suite passed locally against the real Docker target, including malformed-route feedback and the existing qualifier/session/firewall flow. The existing independent non-root three-stage E2E passed on the same final target, matching its three baked Flags. Rules and Updates screenshots were inspected. The source was built using a session-only CA secret for the Cloud proxy; TLS verification stayed enabled. The public information pages add no runtime service. See MAIN_RELEASE_READINESS_REVIEW.md for related CI diagnoses and pending work.

### Project hostname and Soccer exploration follow-up

Usage, Soccer, Pollution and Oouch now use reserved `.trytopwn.test` runtime hostnames consistently with their routes, cookies, OAuth callbacks, seed data, health checks, clients and CI aliases. Historical source observations retain original domains. Normal full-target evidence on application/test commit `a7835f7`:

- Usage [#48475246698](https://github.com/10010100111000/AttackBoxModule/actions/runs/48475246698): real blog/member workflows plus canonical redirect/query and session destination checks passed.
- Soccer [#48475246971](https://github.com/10010100111000/AttackBoxModule/actions/runs/48475246971): 117 normal checks passed. Six public information pages have working shared navigation and return links; no hidden management path or ticket host is disclosed. Own-ticket WebSocket, member sessions and persisted ticket are checked on the actual target. Public-home/ticket-office screenshots inspected.
- Pollution [#48475246702](https://github.com/10010100111000/AttackBoxModule/actions/runs/48475246702): 60 normal desktop checks passed on all three vhosts. Redacted developer overview inspected.
- Oouch [#48475246457](https://github.com/10010100111000/AttackBoxModule/actions/runs/48475246457): 143 normal checks passed, including real consent, own-account association and subsequent OAuth sign-in. Linked member profile screenshot inspected.

Soccer's extra static information pages are documented reconstruction additions based on the current club business, not a claim to original private source. All six pages and public CSS total 10,807 bytes and introduce no new target service. Oouch and Pollution normal desktop workflows now run on scoped PR and main changes. The normal-page review count stays 68 applicable Labs; the wider original-page completeness audit is separate.
