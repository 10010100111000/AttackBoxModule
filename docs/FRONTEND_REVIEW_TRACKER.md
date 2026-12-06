# Main Frontend Review Tracker

> Catalog baseline synced with `main` at `5da759608d547d48a413888ea99f5a3c42cd98e8` (2026-12-07). The audit branch contains the current main head as a merge parent.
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
| Reviewed | 52 | 37 reviews already in main plus Bike, Codify, Down, Outbound, Pollution, Precious, BoardLight, Cat, CodePartTwo, Delivery, HackNet, Health, Imagery, Nocturnal and Perfection completed on this working branch. Do not repeat this work without a concrete regression. |
| Partial | 6 | Previous's and Shocker's desktop Chromium reviews are in progress; other partial reviews remain open. |
| Not reviewed | 1 | No reliable prior frontend-review evidence found in the merged main history. |
| Not applicable | 2 | Expressway and Funnel are intentionally network-services Labs with no HTTP/Web application; no frontend review or mock site applies. |
| **Not fully complete** | **7** | Partial + Not reviewed; excludes the two not-applicable service Labs. |
| **Total in main** | **61** | Includes the newly merged HTB Pollution and Expressway Labs. |

This tracker separates completed work from partial evidence rather than counting every successful attack-chain E2E as a frontend review. Pollution and Expressway were added to `main` after the original 59-Lab baseline. Bike, Codify and Down's desktop browser reviews are complete. Pollution's expanded review is still in progress.

## Reviewed — 52

| Lab | Existing main evidence |
|---|---|
| Alert | PR #149, #196 — contact feedback and inert Donate control |
| Base | PR #174 — real public contact workflow |
| Bike | Audit branch CI #47700612945 — 1440×1000 desktop Chromium verifies the landing page, local stylesheet, required subscription form, normal POST result, no horizontal overflow and no browser JavaScript errors. Screenshots and a 14-check report were uploaded. [CI #47700612945](https://github.com/10010100111000/AttackBoxModule/actions/runs/47700612945) |
| Bashed | PR #233 — public website and normal workflows |
| BoardLight | Audit branch CI #105 — desktop Chromium verifies public Home/About/Services/Contact, contact validation and persistence, native Dolibarr login, Customers/Products/Orders/Invoices and Website editor; full Web → SSH → Root, restart and health checks passed. [CI #105](https://github.com/10010100111000/AttackBoxModule/actions/runs/47629979076) |
| BountyHunter | PR #238 — public pages and desktop browser acceptance |
| Cap | PR #230 — dashboard navigation and downloads |
| Cat | Audit branch CI #105 — desktop Chromium verifies public routes, local assets, registration/login, contest uploads, admin detail/reject/accept and empty state; full Web → SSH → Gitea → Root chain and three Flags pass. [CI #105](https://github.com/10010100111000/AttackBoxModule/actions/runs/47630720008) |
| Chemistry | PR #210 — Home/Login/Register/Dashboard/Structure and Monitor workflows |
| CodePartTwo | Audit branch CI #105 — desktop Chromium verifies landing, Login/Register, source download, Dashboard, JavaScript result/error states, save/load/delete and logout; normal business, persistence and independent Web → User → Root E2E all pass. [CI #105](https://github.com/10010100111000/AttackBoxModule/actions/runs/47631620334) |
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
| Precious | Audit branch CI #47703331274 — 1440×1000 Chromium verifies the URL-to-PDF page, required URL input, empty-field browser validation, unsupported-protocol feedback and a real PDFKit/wkhtmltopdf download with a valid `%PDF-` signature. All 12 checks passed; screenshot inspected. [CI #47703331274](https://github.com/10010100111000/AttackBoxModule/actions/runs/47703331274) |
| Pollution | Audit branch CI #47704220803 — 1440×1000 Chromium verifies Collect public/contact/register/login/logout/admin-denial flows, real MyBB terms agreement/registration/login/thread/permission-checked attachment download, and Developer Basic Auth/application login/navigation/logout. All 60 checks passed. Fixed two real UI defects found during screenshot review: stray PHP output in the Developer Portal header and the missing Collect `/logout` rewrite. Screenshots inspected. [CI #47704220803](https://github.com/10010100111000/AttackBoxModule/actions/runs/47704220803) |
| Perfection | Audit branch CI #47693944790 — desktop Chromium verifies Home/About, calculator navigation, five-row form, local CSS, normal weighted result, invalid-weight and category-allowlist feedback; the same workflow passes HTTP ERB SSTI → Hashcat → SSH → sudo, exact User/Root Flags and restart. [CI #47693944790](https://github.com/10010100111000/AttackBoxModule/actions/runs/47693944790) |
| Photobomb | PR #141, #239 — catalog, gallery, help, quote and real printer flow |
| Race | PR #236 — desktop Chromium page create/edit/save/render/delete and reset email |
| Soccer | PR #150, #208 — supporter portal and ticket workflows |
| Trick | PR #144 — Payroll business data and navigation |
| Underpass | PR #192, #236 — native daloRADIUS subscriber CRUD and documented boundaries |
| Usage | PR #166, #202 — Daily Blogs community and Challenge access review |
| Validation | PR #240 — real registration/account flow and cookie behavior |
| WonderCMS XSS | PR #200 — publisher pages and contact form |
| Zipping | PR #148, #206 — cart, checkout and order receipts |
| Union | PR #241 — eligibility AJAX, qualifier and firewall flow |

## Partial — 6

| Lab | Existing evidence / reason still open |
|---|---|
| Artificial | PR #217 verifies the app/player path; PR #225 navigation/auth follow-up is still open. Review the merged-main UI and reconcile only after the follow-up is resolved. |
| Previous | Independent desktop Chromium review added on `audit/main-frontend-review`. Covers PreviousJS landing, NextAuth invalid/valid sign-in, anonymous Docs/download redirects, protected docs navigation, local CSS, desktop layout and the normal TypeScript example download. Initial browser run found the middleware redirecting to `localhost:3000`; fixed by setting the NextAuth internal URL to `127.0.0.1:3000` and forwarding `X-Forwarded-Host`. The rerun also asserts the public hostname is preserved. Workflow [#47704507322](https://github.com/10010100111000/AttackBoxModule/actions/runs/47704507322) is running. The Examples page contains the Web Flag and is deliberately excluded from screenshots. |
| Shocker | Independent desktop Chromium review added on `audit/main-frontend-review`. Checks the original Apache Debian landing page and real `/cgi-bin/user.sh` output without sending a Shellshock payload. Workflow [#47704804219](https://github.com/10010100111000/AttackBoxModule/actions/runs/47704804219) is running. |












| Sau | PR #224 verifies Request Baskets and Maltrail normal workflows; complete page/navigation review remains. |
| Shared | PR #237 verifies storefront, catalogue, search, cart and checkout business; complete visual/navigation review remains. |
| Strutted | PR #213 verifies image-hosting, SQLite share links and ZIP download; complete page/navigation review remains. |

## Not reviewed — 5

- Soulmate

## Not applicable — 2

- Expressway — confirmed by `labs/expressway/README.md` and `Dockerfile`: SSH, IKEv1/IPsec and TFTP only; no HTTP listener or player-facing website. Do not invent a frontend or add a mock HTTP service.

- Funnel — confirmed by `labs/funnel/README.md` and `Dockerfile`: real vsftpd, OpenSSH and PostgreSQL only; no HTTP listener or player-facing website. The database is intentionally loopback-only and reached through SSH forwarding. Do not add a mock HTTP service.

## Current working branch

- Branch: \`audit/main-frontend-review\`
- BoardLight is complete on this branch; its changes originated from the closed, unmerged PR #243 and were corrected and verified by CI #105.
- Cat is complete on this branch; the original public PHP application, browser-tested business workflows and vulnerable attack path remain intact.
- CodePartTwo is complete on this branch; its landing/auth/dashboard fixes and real desktop-browser acceptance passed CI #105.
- PR #227 was closed without merging after its relevant UI changes were transferred to this branch; its Reviews placeholder was deliberately not adopted because the route does not exist.
- Delivery is complete on this branch; its landing-page ticket-status route is corrected and all three application interfaces pass desktop Chromium acceptance.
- Health, Imagery, Nocturnal and Perfection are complete on this branch. Imagery's desktop browser, target-local admin reviewer, full three-Flag player chain and restart checks passed CI #47689947105. Artificial remains partial while PR #225 is open. Nocturnal and Perfection are complete; continue with Outbound next and do not create a per-Lab PR.
- Perfection's desktop browser and full attack-chain acceptance passed in CI #47693944790.
- Main is synchronized into this branch through merge commit `4b55bb752635903401e017fb3eb0f7082c81e836`; current `main` head `5da759608d547d48a413888ea99f5a3c42cd98e8` is an ancestor of this audit branch (0 commits behind). Expressway is not applicable to frontend review (no web application); Pollution remains partial pending its expanded desktop browser run; Codify, Bike and Down are complete on this branch.
- PR #243 was closed without merging so there is no per-Lab PR. Its changes were retained on this branch.
- Pollution is complete on this branch. Desktop Chromium CI #47704220803 passed all 60 checks across Collect, real MyBB registration/login/attachment download and the Developer Portal. Screenshot review found and fixed the Developer Portal's stray PHP close tag and the missing Collect `/logout` rewrite; final screenshots were inspected.
- Outbound is complete on this branch. Desktop Chromium CI #47702988059 passed all 33 checks for Roundcube login, SMTP/Sent delivery, Jacob mailbox search, message reading and identity save/restore. Screenshots were inspected; no message bodies or Flag values were exposed.
- Precious is complete on this branch. Desktop Chromium CI #47703331274 passed all 12 checks; the real PDFKit/wkhtmltopdf download and 1440×1000 screenshot were inspected. The browser review exercises only normal conversion and does not execute the vulnerability payload.
- Previous: independent desktop Chromium workflow #47704507322 is running after fixing the localhost redirect. It verifies that anonymous Docs and download redirects preserve the public `previous.test` hostname.
- Shocker: independent desktop Chromium workflow #47704804219 is running. It checks the authentic Apache default page and CGI identity output only; the Shellshock payload remains outside this UI review. It checks public and protected PreviousJS routes, NextAuth login/error states, sidebar navigation and normal example download; the Examples page is never screenshotted because it contains the Web Flag.
- Codify is complete on this branch. Desktop Chromium CI #47701149923 passed all 88 checks across six pages, navigation, links, local assets, direct Express routes and editor success/error/timeout states; screenshots were inspected.
- Down is complete on this branch. Desktop Chromium CI #47701783329 passed all 17 checks; the public and hidden expert-mode screenshots were inspected. The browser's numeric input restriction is preserved as part of the original parameter-injection learning path.
- Bike is complete on this branch. Desktop Chromium CI #47700612945 passed all 14 checks; screenshots were inspected and the landing/form layout is clean at 1440×1000.
- Continue by adding each Lab's review/fixes/tests and updating this file in the same branch.
- Open **one consolidated PR only after the batch is complete**.
