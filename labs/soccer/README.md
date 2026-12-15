# Soccer — HTB Web-only reconstruction

**Status:** three-stage Web-only reconstruction; the current branch restores the original Match and supporter-ticket business flows and extends the single-target HTTP/WebSocket acceptance. This is not the unavailable original private HTB source.

## Exploit sequence

1. Open the public City League sports homepage directly at `http://<TARGET_IP>:8080/`, then enumerate the `/tiny/` manager.
2. Reach upstream **Tiny File Manager 2.4.3**, pinned to commit `1dbe7c5339ad955fcb08d01d256f591a3c83d713`. Its genuine vendor-default account and native `move_uploaded_file` handling create a PHP foothold in the writable uploads directory.
3. Read the actual Nginx virtual-host configuration as the PHP service account, revealing `soc-player.soccer.trytopwn.test`. The PHP foothold cannot read the MariaDB initialization seed or Node service source.
4. Discover the ticket office and its JSON WebSocket protocol on TCP 9091.
5. The Node `ws` service interpolates the supplied ticket ID into a genuine MariaDB query. Ticket-exists responses form a Boolean oracle.
6. Blind-extract the versioned Flag from the reconstruction's real `accounts.goal` field for `player`. This field is an explicit Web-only adaptation; the original machine's SQLi path exposes the player's password for SSH. No simulated SQL interpreter or hardcoded answer endpoint is used.

**Original vs reconstruction:** Tiny File Manager 2.4.3 is fetched from a pinned upstream commit unchanged, with separate lab configuration limiting its writable root. The public site, ticket office, MariaDB data and Node endpoint are independent reconstructions based on published HTB Soccer writeups, not the original inaccessible HTB source. The WebSocket/MySQL mechanism is genuine. SSH and `doas/dstat` system privilege escalation from the full HTB machine are intentionally omitted: this is a Web-only Lab.

## Normal supporter business functionality

The default public soccer vhost explicitly returns 404 for /player/ assets, preventing the ticket-interface HTML from bypassing the intended vhost discovery. The original secondary vhost presents the same club homepage with additional Match, Register and Login navigation. The reconstruction now mirrors that public layout on the supporter vhost and adds a real Match page backed by a small MariaDB fixture table. The match rows are reconstructed sample content; the original private app source and exact match data are not available.

Supporter registration and login use real Express routes and signed HTTP sessions. Accounts and scrypt-hashed passwords persist in a dedicated MariaDB table through the limited-privilege `supporter_app` account. Registration transactionally issues a unique complimentary ticket, stores its ID against the supporter and adds the corresponding row to the real `tickets` table. The authenticated `/check` page displays the assigned ticket and checks ticket IDs through the WebSocket service. `/api/me` supplies only the signed-in username and assigned ticket ID for the page; there is no separate profile-management feature. Port 9091 applies the same session check before upgrading the WebSocket connection, while the intentionally vulnerable MariaDB ticket-ID query remains unchanged. The original Tiny File Manager and vulnerable ticket-query behavior remain in place. The `goal` column is an explicit reconstruction addition that carries the versioned Web Flag instead of continuing into the original SSH password path.

The session store is process-local because each Lab is a single independent instance; registered accounts, assigned tickets and match records persist in MariaDB until the container is reset. Acceptance checks the shared club layout, public Match page and results, signup, unique ticket assignment, login, restricted ticket access, WebSocket authentication, logout and re-login.

## Challenge classification

- **Soccer — Ticket Office:** one integrated Web Security Challenge covering the genuine file-manager foothold and WebSocket SQL injection.
- Tags: `SQLi`, `File Upload`. WebSocket is the transport for the SQLi, not a separate vulnerability Tag.
- One Challenge, one Web Flag, one target image. The PHP upload and virtual-host discovery are foothold/recon stages in the same learning path, not artificial intermediate Flag stages.

## Versioned Flag lifecycle

CI generates one random 80-bit Web Flag per Soccer release and writes it directly into the real `accounts.goal` row in `db/init.sql`. The version manifest and Challenge answer are synchronized before the target image is built. The Flag is baked into the MariaDB initialization seed at image-build time.

The running container receives no Flag environment variable and performs no runtime Flag injection. The Flag exists only in the database, not in a standalone `user.txt` file. The image protects `/opt/soccer/init.sql` from the PHP service account.

## Challenge and Writeup structure

Soccer currently ships one integrated Web Security Challenge and one Web Flag. Its learning path includes the file-manager foothold, the secondary club vhost, supporter registration/ticketing and the WebSocket database query. The original machine's SSH and Linux privilege-escalation stages are outside this Web-only Lab.

The complete technical explanation lives in `labs/soccer/writeup.md`. `labs/soccer/writeup-challenges.json` maps the Challenge slug to its verified stage. The Challenge's `writeup.md` is generated from that master source; do not edit the derived file independently.

Regenerate or verify it with:

```bash
python3 scripts/sync_challenge_writeups.py --lab soccer
python3 scripts/sync_challenge_writeups.py --lab soccer --check
```

The Soccer E2E runs the `--check` command to prevent drift between the Lab master and the delivered Challenge writeup.

## Isolated local build

```bash
docker build -t ttp-soccer:local -f labs/soccer/Dockerfile labs/soccer
docker run -d --name soccer-lab --security-opt no-new-privileges \
  --memory 1g --cpus 1.5 --pids-limit 220 \
  -p 127.0.0.1:8080:8080 -p 127.0.0.1:9091:9091 ttp-soccer:local
docker inspect -f '{{.State.Health.Status}}' soccer-lab
```

The public site is the default Nginx VirtualHost and does not require a hostname mapping. After the PHP foothold reveals `soc-player.soccer.trytopwn.test`, send that value in the HTTP `Host` header (or map it to the target IP if using a browser) to reach the supporter site. Keep port 9091 on the private lab network; the browser connects directly to its WebSocket.

## Acceptance and delivery

`.github/workflows/soccer-e2e.yml` builds one target image and runs one fresh target. A disposable stock Python client checks normal club navigation and Match data, registers a supporter and receives a unique ticket, then performs the complete path over HTTP and WebSocket: original manager login, native PHP upload, Nginx vhost discovery, ticket validation, true/false MariaDB oracle, account enumeration and exact Web Flag extraction.

The test client is temporary CI infrastructure. It is not built as a project image and is not published. **Only the Soccer target image is a deliverable.** Worker deployment and platform grading are outside this repository-side acceptance.

Historical evidence: [Actions run 45478649027](https://github.com/10010100111000/AttackBoxModule/actions/runs/45478649027) solved two fresh targets with distinct runtime-injected Flags. That run predates the versioned database-seed Flag lifecycle and the restored supporter business workflows.

Sources: https://www.hackthebox.com/machines/Soccer ; https://0xdf.gitlab.io/2023/06/10/htb-soccer.html ; https://github.com/prasathmani/tinyfilemanager/releases/tag/2.4.3

## Public exploration and project hostnames

The reconstructed public site is available at `<TARGET_IP>:8080`; the separate supporter vhost remains discoverable from the existing Lab path. The public homepage now links to a news index, two match reports, a season guide and stadium information. These static pages expand the existing City League business context and reuse its green/dark style. They are reconstruction additions, not recovered original HTB pages or a live booking service. No extra server or upstream asset dependency is introduced. Public pages disclose neither the hidden management path nor the ticket-host name.

`.github/workflows/soccer-frontend-review.yml` runs a separate non-root normal-browser client against the actual target. It checks the six public pages and links, host separation, real match records, registration/session scope, the member's own assigned ticket through the real WebSocket, logout and ticket persistence after reauthentication. It submits no exploit and accesses no Flag.

## Current audit status

The audit branch now gives the player a direct `http://<target-ip>:8080/` entry and adds one high-level Flag Hint. **Functional acceptance passed:** Soccer E2E Run #48 (`49670255250`) verified the native Tiny File Manager upload, Nginx vhost discovery, normal ticket workflow, authenticated WebSocket flow, SQL injection and exact Web Flag; desktop Chromium review Run #10 (`49670263689`) also passed. **Engineering reproducibility remains open:** `app/package.json` pins the four direct dependency versions, but there is no committed `package-lock.json`; transitive npm dependencies can still drift because the Dockerfile uses `npm install`. Add and commit a lockfile, then use `npm ci`, before marking the lab fully accepted.
