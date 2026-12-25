# Blackout Ops — source-backed reconstruction

Blackout Ops is the Easy Web challenge from HTB Business CTF 2025. The original challenge source archive is described by independent writeups, but no complete public GitHub mirror of the archive was found. This Lab is a source-backed reconstruction, not a claim that the original application source has been recovered.

## Evidence hierarchy

1. **HTB author writeup** — confirms the intended GraphQL user lookup, multipart filename* differential, SVG payload and admin-bot report flow: https://github.com/hackthebox/business-ctf-2025/blob/master/web/Blackout%20Ops/README.md
2. **LAC security team** — publishes Express/Busboy upload code, the OpenResty Lua validator, verifyAccount, me, and a second malformed Content-Disposition bypass: https://devblog.lac.co.jp/entry/20250606
3. **Ilias1988** — documents the source archive layout, random admin password, bot navigation to port 1337, Nunjucks autoescape, report innerHTML, and the local admin-browser-to-public-upload route: https://ilias1988.me/writeups/hackthebox/challenges/web/blackout-ops/
4. **Bin-Chicken-Cartel** — independently corroborates the admin report `innerHTML` sink, `visitReport` resolver dispatch, `/flag.txt`, hardcoded session secret and plaintext admin credentials: https://github.com/Bin-Chicken-Cartel/HTB-Global-Cyber-Skills-Benchmark-CTF-2025-Operation-Blackout/blob/main/Web/Blackout-Ops.md
5. **Community reproductions** — include duplicate filename handling and additional browser automation variants: https://github.com/KOREONE42/HackTheBox-Stuff/blob/main/Challenges/Web/Blackout%20Ops/exploit.py and https://github.com/DanielCesar7/DanielCesar7/tree/main/Writeups/Certificaciones/HTBAcademy/CWES/CWES_Preparation_CTF/Challengue/Blackout%20Ops

The source snippets disagree on the exact multipart bypass variant because they exercise different parser edge cases. The reconstruction keeps the upstream Lua validator and legacy Busboy parser, and the harmless player smoke covers the author-documented filename* form, LAC's quoted-parameter form, and duplicate filename form independently.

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
2. OpenResty reads multipart request bodies and checks the ordinary filename extension against its allow-list. Busboy 0.3.1 interprets extended, repeated and malformed quoted parameters differently. The Node route stores the filename and bytes without content inspection.
3. Uploaded files are served publicly under /files/. The database records filename, byte size, upload time and uploader.
4. A verified user submits an incident report. The resolver stores it, obtains the randomly generated admin credentials and asks the Puppeteer bot to visit the supplied HTTP(S) evidence URL. The bot waits for the report payload's follow-up navigation to /dashboard, matching the observed bot contract.
5. The admin route reads the Web Flag from /flag.txt. The Nunjucks template renders the page, then the browser fetches reports and concatenates attacker-controlled report fields into innerHTML.
6. Two independent browser paths are retained:
   - The HTB author's intended route uploads an SVG through the multipart parser differential and asks the bot to open that file.
   - The independent stored-XSS route places markup in report details and asks the bot to open /admin; the handler can use the admin session to upload a local proof file, which is then retrievable through public /files/.

## Tests

- tests/content_contract.py: static source/manifest contract.
- tests/parser_diff_smoke.py: verifies GraphQL introspection, registration response, user(email) and me inviteCode exposure, normal SVG rejection, ordinary image upload, filename*, duplicate filename, LAC's malformed quoted parameter and public retrieval of harmless marker bytes.
- tests/html_bot_smoke.py: starts from registration, login and verification; uploads a harmless HTML file using the exact LAC malformed quoted-filename header; submits that file as evidence; verifies the admin bot executes it and creates a harmless public canary file.
- tests/admin_bot_smoke.py: starts from registration, login and verification; submits a report; verifies the admin browser reads the protected h4 Flag, uploads it through the normal same-origin upload route, and makes it retrievable anonymously. The expected value comes from the release manifest.
- tests/Dockerfile.attacker: runs the parser, HTML-bot and exact-Flag player smoke tests against the target.

## Local Docker acceptance

Run these commands from the repository root. They build the target and the independent player image without adding or invoking a GitHub Actions workflow.

```sh
python3 labs/blackout-ops/tests/content_contract.py

docker network create blackout-ops-test

docker build -t ttp-blackout-ops:local \
  -f labs/blackout-ops/Dockerfile labs/blackout-ops

docker run -d --name blackout-ops-target \
  --network blackout-ops-test \
  --network-alias blackout-ops-target \
  -p 1337:1337 \
  ttp-blackout-ops:local

for attempt in $(seq 1 90); do
  status="$(docker inspect -f '{{.State.Health.Status}}' blackout-ops-target)"
  [ "$status" = healthy ] && break
  [ "$status" != unhealthy ] || { docker logs blackout-ops-target; exit 1; }
  sleep 2
done
test "$(docker inspect -f '{{.State.Health.Status}}' blackout-ops-target)" = healthy

docker build -t ttp-blackout-ops-attacker:local \
  -f labs/blackout-ops/tests/Dockerfile.attacker labs/blackout-ops

docker run --rm --network blackout-ops-test \
  ttp-blackout-ops-attacker:local

docker rm -f blackout-ops-target
docker network rm blackout-ops-test
```

The attacker image runs the parser differential smoke, LAC malformed-header HTML-to-admin-browser smoke, and exact Web Flag stored-XSS acceptance in sequence. The target exposes port 1337; Node remains bound to loopback port 3000.

## Reconstruction boundaries

- The original source ZIP and package lock are not publicly mirrored in the repositories searched. Exact transitive package versions and original admin seed details therefore remain reconstruction choices.
- @blackout.ttp replaces the original @blackouts.htb registration suffix for TryToPwn.
- The challenge Flag is a TTP release Flag, not the original HTB Flag.
- No host mount, Docker socket, privileged container or container escape is used.
- No CI workflow has been added or triggered while implementation is still in progress.

## Current status

The application, original parser differential behavior, random admin initialization and player-side tests are in the branch. Python/JavaScript/shell syntax checks pass. A local source-level simulation confirms the filename*, duplicate and LAC malformed-header interpretations; a SQLite simulation confirms fresh initialization and migration from the earlier scaffold schema; cross-file checks confirm the Flag path and Node/OpenResty/Bot port topology. The actual Docker image, target startup, network parser smoke and browser Flag E2E still require runtime execution; no container runtime pass is claimed.
