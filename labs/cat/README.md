# HTB Cat — single-target reconstruction

**Status:** implementation and single-target smoke CI are in place; full player-path E2E is still being completed. The original PHP application files and visual assets are reused from a public source mirror. The target uses one Debian-based container; PHP, SSH, local SMTP, upstream Gitea 1.22.0 and both real Chromium review workflows run inside that one target.

## Preserved attack chain

1. Exposed Git metadata discloses the original PHP application source.
2. The public registration flow stores an unescaped username. The real admin review browser opens the original cat detail page, where the Owner field renders that username without HTML escaping. PHP session cookies remain script-readable.
3. The admin-only acceptance endpoint passes the cat name directly into a SQLite INSERT statement. The real SQLite engine supports the original stacked-query file-write path, which produces a PHP webshell under the Apache document root.
4. The web foothold exposes the real SQLite user table. The rosa hash is crackable and the real OpenSSH service accepts the recovered password.
5. rosa belongs to adm and can read Apache access logs. Axel's original GET-based login flow records the plaintext password in the access log; that credential works for SSH and exposes user.txt.
6. Axel's mailbox points to a private Employee Management repository on a localhost-only Gitea 1.22.0 instance. SMTP on localhost:25 delivers messages to jobert. The real Chromium reviewer opens the submitted repository URL and clicks the repository-description link, exercising CVE-2024-6886 in the actual Gitea binary.
7. The XSS runs in the authenticated Gitea browser context and can read the private repository's index.php. Its Basic Auth password is reused by Linux root.

## Network surface

Only HTTP/80 and SSH/22 are exposed by the target. Gitea binds to 127.0.0.1:3000 and SMTP binds to 127.0.0.1:25. Players use SSH local forwarding to reach Gitea. Mail is submitted through the real local sendmail interface to jobert@localhost; the SMTP listener remains loopback-only. The website host is cat.trytopwn.test; add the target IP and that hostname to the player's hosts file.

## Fidelity notes

- The original public Cat PHP source, CSS, images and business routes are retained from the pinned source mirror.
- The application uses the original /databases/cat.db location, original user hashes, empty pending-submission table and accepted-cat records.
- The Gitea service is the upstream 1.22.0 binary, not a fake Git UI or a reimplemented CVE.
- The private Employee Management repository preserves the recovered README and Basic Auth entry point. Its dashboard, styling and Chart.js asset are reconstructed as a working development prototype because the original private repository source is not publicly available.
- Chart.js 2.9.4 is an upstream MIT-licensed dependency; see THIRD-PARTY-NOTICES.md.
- The reviewer is a single real Chromium process which handles both cat submissions and mail-submitted Gitea repositories.
- The target image is the only published deliverable. The temporary player-side E2E client is not part of the target image.

## Build

~~~sh
docker build -t ttp-cat:local -f labs/cat/Dockerfile labs/cat
docker run -d --name cat-local -p 127.0.0.1:8080:80 -p 127.0.0.1:2222:22 ttp-cat:local
docker inspect -f '{{.State.Health.Status}}' cat-local
~~~

The current CI validates Flag generation, startup, the original PHP routes, exposed Git metadata, real Gitea 1.22.0, private repository access, loopback-only internal services, SSH, SQLite seeds, Flag permissions and resource usage. It does not yet claim a full player-path exploit-chain pass.
