# Main Frontend Review Tracker

 > Catalog baseline refreshed against `main` at `c6492af8901807155d5f7e606b0932a0a6b0f912` (2026-12-08, after Yummy, Principal Web-only, Titanic 0.2.0 and the Principal full-chain commits). The audit branch now includes this main head as its first parent; final browser evidence for the three newly added web applications is pending CI.
> This is a review ledger, not a claim that every listed page has pixel-perfect or mobile acceptance.
> All remaining review work is performed on the single long-lived branch \`audit/main-frontend-review\`. Do not open per-Lab PRs.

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
| Reviewed | 61 | 37 reviews already in main plus Bike, Codify, Down, Outbound, Pollution, Precious, Previous, Shared, Shocker, Soulmate, Strutted, BoardLight, Cat, CodePartTwo, Delivery, HackNet, Health, Imagery, Nocturnal, Perfection, Artificial, Sau, Caption and Oouch completed on this working branch. Do not repeat this work without a concrete regression. |
| Partial | 3 | Yummy, Principal and Titanic have been added to the audit scope; independent desktop Chromium workflows are committed and awaiting results. |
| Not reviewed | 0 | Every other applicable Lab has a completed review; the three additions are tracked as partial until CI and screenshot inspection finish. |
| Not applicable | 2 | Expressway and Funnel are intentionally network-services Labs with no HTTP/Web application; no frontend review or mock site applies. |
| **Not fully complete** | **3** | Partial + Not reviewed; excludes the two not-applicable service Labs. |
| **Total in main** | **66** | Includes Yummy, Principal and Titanic added after the 63-Lab baseline. |

This tracker separates completed work from partial evidence rather than counting every successful attack-chain E2E as a frontend review. Pollution, Expressway, Caption and Oouch were added to `main` after the original 59-Lab baseline. Bike, Codify, Down, Outbound, Pollution, Precious, Previous, Shared, Shocker, Soulmate, Strutted, Artificial, Sau, Caption and Oouch have completed independent desktop browser reviews.

## Reviewed — 61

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

## Partial — 0

None. No review is currently in progress; Oouch is the sole not-reviewed Lab.

## Not reviewed — 0

None. All 61 applicable Labs have completed desktop frontend review.

## Not applicable — 2

- Expressway — confirmed by `labs/expressway/README.md` and `Dockerfile`: SSH, IKEv1/IPsec and TFTP only; no HTTP listener or player-facing website. Do not invent a frontend or add a mock HTTP service.

- Funnel — confirmed by `labs/funnel/README.md` and `Dockerfile`: real vsftpd, OpenSSH and PostgreSQL only; no HTTP listener or player-facing website. The database is intentionally loopback-only and reached through SSH forwarding. Do not add a mock HTTP service.

## Current working branch

- Branch: `audit/main-frontend-review`
- All new frontend-review work is committed to this single audit branch; this audit did not create per-Lab PRs. Pre-existing PR #225 remains open, but its head commit is already an ancestor of this branch and its independent player E2E passed in [CI #47490368419](https://github.com/10010100111000/AttackBoxModule/actions/runs/47490368419).
- Shocker is complete on this branch. Desktop Chromium CI #47737912001 passed all 10 checks; the custom landing page and real CGI uptime screenshots were inspected. No Shellshock payload was executed during the UI review.
- Pollution is complete on this branch. Desktop Chromium CI #47704220803 passed all 60 checks across Collect, real MyBB registration/login/attachment download and the Developer Portal. Screenshot review found and fixed the Developer Portal's stray PHP close tag and the missing Collect `/logout` rewrite.
- Outbound is complete on this branch. Desktop Chromium CI #47702988059 passed all 33 checks for Roundcube login, SMTP/Sent delivery, Jacob mailbox search, message reading and identity save/restore. Screenshots were inspected; no message bodies or Flag values were exposed.
- Precious is complete on this branch. Desktop Chromium CI #47703331274 passed all 12 checks; the real PDFKit/wkhtmltopdf download and desktop screenshot were inspected. The browser review exercises only normal conversion and does not execute the vulnerability payload.
- Codify, Down and Bike are complete on this branch. Their independent Chromium runs passed 88, 17 and 14 checks respectively; screenshots were inspected. [Codify #47701149923](https://github.com/10010100111000/AttackBoxModule/actions/runs/47701149923)
- Previous is complete on this branch. Desktop Chromium CI #47738538620 passed all 49 checks, including same-host anonymous redirects and the real example download. Screenshot review found and fixed the empty Examples card icon; the page containing the Web Flag was excluded from screenshots.
- Shared is complete on this branch. Desktop Chromium CI #47740816040 passed all 69 checks across storefront/search/product/cart, secure cross-subdomain checkout, local test order and support pages. The screenshots were inspected; no UI defects were found.
- Soulmate is complete on this branch. Desktop Chromium CI #47741541285 passed all 51 checks against the real CrushFTP-containing target; the dating-site business flow, profile avatar and CrushFTP login screen were inspected. The dashboard detail spacing was fixed and the synthetic avatar is visibly rendered.
- Artificial is complete on this branch: desktop Chromium CI #47753886138 passed all 80 checks, including real HDF5 upload/inference and cross-account model isolation. PR #225's head commit is already included in this audit branch; its changes were covered by this review.
- Sau is complete on this branch: desktop Chromium CI #47753840162 passed all 47 checks, including Maltrail's real authenticated dashboard and native Request Baskets history/delete flow.
- Oouch is complete on this branch: desktop Chromium CI #47794833663 passed all 128 checks across the real Consumer and Authorization applications, including registration, login/logout, profile persistence, OAuth landing, contact submission, role boundaries and local asset/layout checks. Screenshots were inspected; the administrator Documents page was never loaded or captured.
- Caption is complete on this branch: desktop Chromium CI #47790145702 passed all 79 checks, including the real target build, support-ticket JWT persistence, supervisor/operator boundaries and authenticated private GitBucket repository browsing. The official Varnish 6.6.2 source archive is SHA-256 verified. Latest rerun [#47790145702](https://github.com/10010100111000/AttackBoxModule/actions/runs/47790145702) also passed all 79 checks.
- Expressway and Funnel are not applicable to frontend review because they intentionally expose no HTTP/Web application. Do not add mock websites.
- Main is synchronized through merge commit `64db91a637b25116c5372b18044c2e74be29ffa3`; main head `eab2695d58f1520b3e28f1e6eb8ee40b9fa81700` (Oouch PR #249) is the second parent. The branch is zero commits behind main; the ahead count is refreshed before the consolidated PR is opened.
- Open one consolidated PR only after all partial reviews and final checks are complete.
\n\n## 2026-12-08 main refresh and final three reviews\n\n- Main was refreshed to `c6492af8901807155d5f7e606b0932a0a6b0f912`; the audit branch includes this head as a parent before the final review additions.\n- Added `labs/yummy/tests/browser_acceptance.py` and `.github/workflows/yummy-frontend-review.yml`: public routes, desktop layout, image loading, registration/login, reservation persistence, ICS download, journal comment, contact submission and anonymous staff-dashboard denial.\n- Added `labs/principal/tests/browser_frontend_review.py` and `.github/workflows/principal-frontend-review.yml`: public pages, announcement rendering, analyst login, profile persistence, analyst authorization denials and department-scoped manager directory. Existing full-chain workflow remains intact.\n- Added `labs/titanic/tests/browser_acceptance.py` and `.github/workflows/titanic-frontend-review.yml`: public home, navigation, destination cards, valid booking/ticket download and invalid-input feedback. Existing four-Flag full-chain workflow remains intact.\n- These are automated review additions, not yet evidence of passing reviews. Mark each partial until its dedicated workflow passes and the uploaded desktop screenshots/reports are inspected. No mobile viewport/device tests are included.\n