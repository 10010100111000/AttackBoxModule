# Soccer — HTB Web-only reconstruction

**Status:** historical two-fresh-instance Web attack-chain evidence exists. This branch replaces the old runtime-injected Flag mechanism with a versioned, CI-generated Flag baked into the real MariaDB account seed. A new single-target HTTP/WebSocket E2E is required before this revision is marked complete. This is not the unavailable original private HTB source.

## Exploit sequence

1. Discover the public City League sports homepage and enumerate the `/tiny/` manager.
2. Reach upstream **Tiny File Manager 2.4.3**, pinned to commit `1dbe7c5339ad955fcb08d01d256f591a3c83d713`. Its genuine vendor-default account and native `move_uploaded_file` handling create a PHP foothold in the writable uploads directory.
3. Read the actual Nginx virtual-host configuration as the PHP service account, revealing `soc-player.soccer.htb`. The PHP foothold cannot read the MariaDB initialization seed or Node service source.
4. Discover the ticket office and its JSON WebSocket protocol on TCP 9091.
5. The Node `ws` service interpolates the supplied ticket ID into a genuine MariaDB query. Ticket-exists responses form a Boolean oracle.
6. Blind-extract the goal from the real `accounts.goal` record for `player`. No simulated SQL interpreter or hardcoded answer endpoint is used.

**Original vs reconstruction:** Tiny File Manager 2.4.3 is fetched from a pinned upstream commit unchanged, with separate lab configuration limiting its writable root. The public site, ticket office, MariaDB data and Node endpoint are independent reconstructions based on published HTB Soccer writeups, not the original inaccessible HTB source. The WebSocket/MySQL mechanism is genuine. SSH and `doas/dstat` system privilege escalation from the full HTB machine are intentionally omitted: this is a Web-only Lab.

## Normal supporter business functionality

The default public soccer vhost explicitly returns 404 for /player/ assets, preventing the ticket-interface HTML from bypassing the intended vhost discovery. The previous ticket site stored registrations in an in-memory Node.js Map, lacked login/logout and allowed the ticket page and WebSocket to be used anonymously. The new site persists independently registered supporters and scrypt-hashed passwords in a dedicated MariaDB table through the limited-privilege supporter_app account. It uses real express-session HTTP cookies for registration, login, session-protected ticket checks, the account profile and logout. Port 9091 applies the same session check before upgrading the WebSocket connection, but retains its intentionally vulnerable MariaDB ticket-ID query unchanged. The original accounts.goal Flag record and Tiny File Manager remain unchanged. The session store is process-local because each Lab is a single independent instance; registered accounts persist in MariaDB until the container is reset. Acceptance checks signup, restricted ticket access, WebSocket authentication, logout and re-login as normal business workflows.

## Challenge classification

- **Soccer — WebSockets (primary):** WebSocket Boolean-blind SQL injection.
- Secondary categories: SQL injection and file upload.
- One Challenge, one Web Flag, one target image. The PHP upload and virtual-host discovery are foothold/recon stages in the same learning path, not artificial intermediate Flag stages.

## Versioned Flag lifecycle

CI generates one random 80-bit Web Flag per Soccer release and writes it directly into the real `accounts.goal` row in `db/init.sql`. The version manifest and Challenge answer are synchronized before the target image is built. The Flag is baked into the MariaDB initialization seed at image-build time.

The running container receives no Flag environment variable and performs no runtime Flag injection. The Flag exists only in the database, not in a standalone `user.txt` file. The image protects `/opt/soccer/init.sql` from the PHP service account.

## Isolated local build

```bash
docker build -t ttp-soccer:local -f labs/soccer/Dockerfile labs/soccer
docker run -d --name soccer-lab --security-opt no-new-privileges \
  --memory 1g --cpus 1.5 --pids-limit 220 \
  -p 127.0.0.1:8080:8080 -p 127.0.0.1:9091:9091 ttp-soccer:local
docker inspect -f '{{.State.Health.Status}}' soccer-lab
```

When using a browser, resolve both `soccer.htb` and `soc-player.soccer.htb` to the private target address. Keep port 9091 on the private lab network; the browser connects directly to its WebSocket.

## Acceptance and delivery

`.github/workflows/soccer-e2e.yml` builds one target image and runs one fresh target. A disposable stock Python client performs the complete path over HTTP and WebSocket: original manager login, native PHP upload, Nginx vhost discovery, normal ticket checks, true/false MariaDB oracle, account enumeration and exact Web Flag extraction.

The test client is temporary CI infrastructure. It is not built as a project image and is not published. **Only the Soccer target image is a deliverable.** Worker deployment and platform grading are outside this repository-side acceptance.

Historical evidence: [Actions run 45478649027](https://github.com/10010100111000/AttackBoxModule/actions/runs/45478649027) solved two fresh targets with distinct runtime-injected Flags. That run predates this revision and is not evidence for the new baked-Flag lifecycle.

Sources: https://www.hackthebox.com/machines/Soccer ; https://0xdf.gitlab.io/2023/06/10/htb-soccer.html ; https://github.com/prasathmani/tinyfilemanager/releases/tag/2.4.3
