# Blackout Ops — source-backed reconstruction

Blackout Ops is an HTB Business CTF 2025 Web challenge. Independent writeups confirm that the original challenge page offered a downloadable source archive, but no complete public GitHub mirror of that archive was found during repository and code searches. This Lab is therefore a source-backed reconstruction, not a claim that the original application source has been recovered.

## Source evidence

- The official HTB challenge writeup documents the intended GraphQL invite-code disclosure, OpenResty/Busboy multipart differential, SVG XSS and administrator browser path.
- The LAC security team published source excerpts showing the original Express upload route, legacy Busboy constructor, OpenResty Lua allow-list and GraphQL resolvers.
- Ilias1988 documented the downloadable HTB source archive layout, Nunjucks autoescape, admin innerHTML rendering, public /files/ serving and a separate stored-XSS-to-admin-upload path.
- DanielCesar7 published Burp screenshots of the registration response, OpenResty version header, duplicate filename upload and administrator HTML response.

## Reconstructed stack

- Node.js 22.20.0 and Express 4.21.2.
- Apollo Server 4.12.2 with GraphQL 16.9.0.
- Nunjucks 3.2.4 with server-side autoescape enabled.
- Busboy 0.3.1, using the legacy constructor and callback API visible in the LAC source excerpt.
- OpenResty 1.27.1.2 on port 1337 and the upstream lua-resty-multipart-parser; Node listens on loopback port 3000.
- SQLite and a target-local Puppeteer administrator browser.

The exact original package lock was not found in a public source repository. Busboy 0.3.1 is selected because its API matches the independent source excerpt; the exact original version remains to be confirmed against the HTB source archive.

## Reconstructed paths

1. GraphQL register returns inviteCode; login creates the session; verifyAccount marks the account verified.
2. OpenResty Lua checks the ordinary multipart filename extension. The Node Busboy parser uses a different parameter interpretation. The primary official writeup uses filename*; independent reproductions also show duplicate filename and a malformed quoted-parameter variant.
3. The Express upload route stores arbitrary bytes by the filename supplied by Busboy. /files/ serves the upload directory publicly.
4. A verified user submits an incident report. The resolver retrieves administrator credentials and asks the Puppeteer bot to visit evidenceUrl.
5. The Nunjucks admin template renders the Flag into an h4. The report list is subsequently built with client-side innerHTML, allowing a second stored-XSS route.
6. The stored-XSS route can make the admin browser upload the Flag as a .jpg file, which can then be retrieved from /files/.

## Reconstruction boundaries

- The original source archive is not bundled in this repository. If it becomes available, compare its package lock, route code, GraphQL schema, bot timing and Nginx configuration before calling this reconstruction source-identical.
- @blackout.ttp replaces the original @blackouts.htb registration domain for the TryToPwn environment.
- The challenge Flag is a TTP release Flag, not the original HTB Flag.
- No host mount, Docker socket, privileged container or container escape is used.
- No CI workflow has been added or triggered while implementation is still in progress.

## Current status

The source-backed application scaffold and a harmless multipart differential smoke test are present. The smoke test checks ordinary SVG rejection, duplicate filename precedence, filename* handling and public retrieval of uploaded marker bytes. Docker build, clean startup, normal browser regression, admin-browser XSS and exact Flag retrieval remain unverified.
