# Blackout Ops — source-backed reconstruction

Blackout Ops is the Easy Web challenge from HTB Business CTF 2025. The original challenge source archive is described by independent writeups, but no complete public GitHub mirror of the archive was found. This Lab is a source-backed reconstruction, not a claim that the original application source has been recovered.

## Evidence hierarchy

1. **HTB author writeup** — confirms the intended GraphQL user lookup, multipart filename* differential, SVG payload and admin-bot report flow: https://github.com/hackthebox/business-ctf-2025/blob/master/web/Blackout%20Ops/README.md
2. **LAC security team** — publishes Express/Busboy upload code, the OpenResty Lua validator, verifyAccount, me, and a second malformed Content-Disposition bypass: https://devblog.lac.co.jp/entry/20250606
3. **Ilias1988** — documents the source archive layout, random admin password, bot navigation to port 1337, Nunjucks autoescape, report innerHTML, and the local admin-browser-to-public-upload route: https://ilias1988.me/writeups/hackthebox/challenges/web/blackout-ops/
4. **Bin-Chicken-Cartel** — independently corroborates the admin report `innerHTML` sink, `visitReport` resolver dispatch, `/flag.txt`, hardcoded session secret and plaintext admin credentials: https://github.com/Bin-Chicken-Cartel/HTB-Global-Cyber-Skills-Benchmark-CTF-2025-Operation-Blackout/blob/main/Web/Blackout-Ops.md
5. **Hope0351 / Damfadh** — mirror the HTB author walkthrough and preserve challenge screenshots; useful for UI and intended-chain cross-checks: https://github.com/Hope0351/CTF-collection/tree/main/20-events/archives/hackthebox/business-ctf-2025/web/Blackout%20Ops and https://github.com/Damfadh/Database-Write-Up-CTF-3/tree/master/web/Blackout%20Ops
6. **Community reproductions** — include duplicate filename handling and additional browser automation variants: https://github.com/KOREONE42/HackTheBox-Stuff/blob/main/Challenges/Web/Blackout%20Ops/exploit.py and https://github.com/DanielCesar7/DanielCesar7/tree/main/Writeups/Certificaciones/HTBAcademy/CWES/CWES_Preparation_CTF/Challengue/Blackout%20Ops

The source snippets disagree on the exact multipart bypass variant because they exercise different parser edge cases. The reconstruction keeps the upstream Lua validator and legacy Busboy parser, and the harmless player smoke covers the author-documented filename* form, LAC's quoted-parameter form, and duplicate filename form independently. The allow-list differs between sources: the HTB author walkthrough describes jpg, jpeg and png, while LAC's published Nginx source explicitly allows jpg, png and gif. This reconstruction follows the verbatim LAC code and tests .jpeg as rejected.

### Parser differential cases

| Source | Multipart disposition parameters | OpenResty interpretation | Busboy 0.3.1 interpretation |
|---|---|---|---|
| HTB author | filename="image.png"; filename*=UTF-8''attack.svg | image.png | attack.svg |
| LAC source excerpt | a="hoge.png"; "filename="/xss.svg | no filename parameter | filename /xss.svg, reduced to xss.svg by Busboy's basename handling |
| Community variant | filename="image.png"; filename="duplicate.svg" | first filename: image.png | last filename: duplicate.svg |

The key distinction is not an SVG MIME-type trick. The Lua validator and Node upload route independently parse the same Content-Disposition header. The Lua code extracts only the ordinary filename parameter; the legacy Busboy parser has different parameter handling. The smoke test uses harmless marker bytes and checks the saved filename through the public static route.

## Reconstructed stack

- Node.js 22.20.0, Express 4.21.2, Apollo Server 4.12.2 and GraphQL.js 16.9.0.
- Nunjucks 3.2.4 with server-side autoescape enabled.
- Busboy 0.3.1. Its constructor and file callback match the LAC source excerpt; this version is a source-compatible reconstruction choice, not a verified original lockfile value.
- OpenResty 1.27.1.2 on container port 1337, proxying Node on loopback port 3000.
- The upstream lua-resty-multipart-parser, vendored at the pinned source revision.
- SQLite and a target-local Puppeteer administrator browser.
- The administrator password is generated randomly during first database initialization; it is not a fixed challenge credential.

## Reconstructed behavior

1. Registration creates a user and returns that user's inviteCode. Login creates the session; verifyAccount accepts the returned code. The user(email) query also exposes the user's inviteCode.
2. OpenResty reads multipart request bodies and checks the ordinary filename extension against its allow-list. Its case-insensitive upload location also covers Express's case-insensitive and non-strict route aliases. Busboy 0.3.1 interprets extended, repeated and malformed quoted parameters differently. The Node route stores the filename and bytes without content inspection.
3. Uploaded files are served publicly under /files/. The database records filename, byte size, upload time and uploader.
4. A verified user submits an incident report. The resolver accepts an evidence URL based on its http:// or https:// prefix, stores the report, obtains the randomly generated admin credentials and asks the Puppeteer bot to visit it. The bot waits for the report payload's follow-up navigation to /dashboard, matching the observed bot contract.
5. The admin route reads the Web Flag from /flag.txt. The Nunjucks template renders the page, then the browser fetches reports and concatenates attacker-controlled report fields into innerHTML.
6. Three source-backed browser paths are retained:
   - The HTB author's intended route uploads an SVG through the filename* multipart differential and asks the bot to open that file; the player E2E verifies this route can retrieve the exact Web Flag.
   - The LAC source variant uses the malformed quoted-filename parameter to upload an HTML file, then asks the bot to open it.
   - The independent stored-XSS route places markup in report details and asks the bot to open /admin; the handler can use the admin session to upload the Flag through the ordinary upload feature, after which it is retrievable through public /files/.

## Tests

- tests/content_contract.py: static source/manifest contract.
- tests/parser_diff_smoke.py: verifies GraphQL introspection, registration response, user(email) and me inviteCode exposure, pre-verification upload denial, ordinary-user denial on `/admin` and `incidentReports`, normal SVG and empty-filename rejection, filename*, duplicate filename, LAC's malformed quoted parameter, public retrieval, the exact LAC jpg/png/gif allow-list (.jpeg is rejected), upload metadata/uploader fields, and guarded `/upload/` plus `/UPLOAD` aliases.
- tests/html_bot_smoke.py: starts from registration, login and verification; tests the exact LAC malformed-header HTML upload and the HTB filename* SVG upload; verifies both execute in the admin browser, then uses the official SVG path to read the protected /admin Flag, upload its exact value through the same-origin upload endpoint and compare the public file with the release manifest.
- tests/admin_bot_smoke.py: starts from registration, login and verification; submits a report; verifies the admin browser reads the protected h4 Flag, uploads it through the normal same-origin upload route, and makes it retrievable anonymously. The expected value comes from the release manifest.
- tests/Dockerfile.attacker: runs parser, HTML-bot and exact-Flag player smoke tests against the target.
- tests/run_local_acceptance.sh: one-command local Docker build, health wait, player acceptance and cleanup; it does not invoke GitHub Actions.
- `.github/workflows/blackout-ops-published-image.yml`: pulls the immutable GHCR release, verifies its manifest digest against the Catalog, starts that exact published image and runs the independent player suite against it.

## Local Docker acceptance

Run one command from the repository root. It executes the static contract, builds the target and independent attacker images, waits for target health, runs all three player smoke suites, and removes its temporary container and network on exit. It does not invoke GitHub Actions.

```sh
sh labs/blackout-ops/tests/run_local_acceptance.sh
```

If host port 1337 is already occupied, choose another published port:

```sh
HOST_PORT=1338 sh labs/blackout-ops/tests/run_local_acceptance.sh
```

The target still listens on container port 1337; Node remains bound to loopback port 3000.
The admin browser retains normal HTTP(S) navigation to evidence URLs, including non-loopback destinations. The deterministic E2E proof uses the same-origin upload route rather than depending on a third-party webhook.

## Reconstruction boundaries

- The original source ZIP and package lock are not publicly mirrored in the repositories searched. Exact transitive package versions and original admin seed details therefore remain reconstruction choices.
- @blackout.ttp replaces the original @blackouts.htb registration suffix for TryToPwn.
- The challenge Flag is a TTP release Flag, not the original HTB Flag.
- No host mount, Docker socket, privileged container or container escape is used.
- A branch-scoped Docker acceptance workflow runs for Blackout Ops code, tests, vendored parser and challenge metadata; documentation-only changes do not start another full Docker run.

## Published image

The first immutable GHCR release is `v1.0.0`.

```sh
docker pull ghcr.io/10010100111000/attackbox-labs:blackout-ops-v1.0.0
```

- Immutable image: `ghcr.io/10010100111000/attackbox-labs:blackout-ops-v1.0.0`
- Commit tag: `ghcr.io/10010100111000/attackbox-labs:blackout-ops-sha-06ef0b70e30c`
- Manifest digest: `sha256:4daf4f9d69d17ee4788463ff05ac598eb2b88e6d520a90c34f68ce6a618443d1`
- Release evidence: https://github.com/10010100111000/AttackBoxModule/actions/runs/51755458546
- Catalog state: `versioned` in `catalog/lab-images.json`.
- Published-image acceptance: https://github.com/10010100111000/AttackBoxModule/actions/runs/51756421737 (pull, digest check, healthy startup and full player suite all passed).

Deploy by the immutable version tag or digest; do not use a floating tag.


The published artifact was subsequently pulled from GHCR and tested directly in run [#51756421737](https://github.com/10010100111000/AttackBoxModule/actions/runs/51756421737). The pulled linux/amd64 image digest matched the Catalog, the container reached healthy status, and the full independent player suite passed against the registry image.

## Current status

**Corrected runtime acceptance passed on 2026-12-25.** GitHub Actions run [#51754443233](https://github.com/10010100111000/AttackBoxModule/actions/runs/51754443233) completed successfully at commit `7e99e79aa035a6788ff98d2e0516de00d9007938`. The separate workflow lint run [#51754443225](https://github.com/10010100111000/AttackBoxModule/actions/runs/51754443225) also passed.

The run executed the static content contract, built both target and attacker images, started a clean target container, waited for Node and OpenResty health checks, and completed all player acceptance suites.

Verified against the corrected Docker runtime:

- Multipart differential HTTP cases: ordinary SVG rejection, extended `filename*`, duplicate filename and the LAC malformed quoted-parameter form; public file retrieval and upload metadata.
- Account flow and authorization: registration, login, invite-code disclosure, verification, pre-verification upload denial, and non-admin denial for protected admin routes and report queries.
- Administrator browser: LAC HTML upload and HTB-author filename* SVG upload both execute in the browser.
- HTB-author SVG upload path: the admin browser reads the protected page and publishes the exact Web Flag through the same-origin upload route; the player test compares it with the release manifest. This local proof channel avoids a third-party webhook dependency while retaining the original HTTP(S) browser navigation behavior.
- Independent stored-XSS path: the admin browser publishes the exact Web Flag and the player retrieves it anonymously.
- Docker build: the non-root Puppeteer browser launch/close check and OpenResty configuration test both pass.

The local runner completed with `PASS: Blackout Ops parser, admin-browser and exact Web Flag acceptance`. The Docker image and runtime no longer set HTTP(S)_PROXY variables or Chromium proxy flags. Public-webhook delivery itself is not exercised in CI; the E2E proof uses the target's normal same-origin upload channel. SQLite fresh-schema and legacy upload-table migration simulations remain documented in `source-lock.json`.
